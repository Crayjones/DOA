"""Turn a Parallel Workloads Archive log into job files in data/.

Usage:
    python3 pwa_data.py --list                          # show available logs
    python3 pwa_data.py KTH-SP2-1996-2.1-cln --sizes 4 6 8 10
    python3 pwa_data.py path/to/log.swf --sizes 4 6 8 10   # a file you already have

Given a log name from --list, the log is downloaded from the archive
(https://www.cs.huji.ac.il/labs/parallel/workload/logs.html) into traces/.
It tries the archive with Python first, then with the system's curl command
(curl.exe on Windows), then the Wayback Machine's copy. If all three fail,
it prints a direct link so you can download the file in your browser.

Each line of a log is one job with 18 numbers; the 4th is its run time in
seconds.
Lines starting with ';' are comments. We keep only jobs with a run time
> 0 and take the first n of them (after --offset) for each size.
"""

import argparse
import gzip
import json
import os
import shutil
import subprocess
import urllib.request

ARCHIVE = "https://www.cs.huji.ac.il/labs/parallel/workload/"
LOGS_PAGE = ARCHIVE + "logs.html"
# Backup copy, used only if the archive's own site refuses the download.
WAYBACK = "https://web.archive.org/web/2023id_/" + ARCHIVE

# Every log listed on the archive's logs page (log name: folder on the site).
# "-cln" logs are the archive's cleaned versions; prefer those.
LOGS = {
    "ANL-Intrepid-2009-1":       "l_anl_int",
    "CEA-Curie-2011-1":          "l_cea_curie",
    "CEA-Curie-2011-2":          "l_cea_curie",
    "CEA-Curie-2011-2.1-cln":    "l_cea_curie",
    "CIEMAT-Euler-2008-1":       "l_ciemat_euler",
    "CTC-SP2-1995-2":            "l_ctc_sp2",
    "CTC-SP2-1996-3":            "l_ctc_sp2",
    "CTC-SP2-1996-3.1-cln":      "l_ctc_sp2",
    "DAS2-fs0-2003-1":           "l_das2",
    "DAS2-fs1-2003-1":           "l_das2",
    "DAS2-fs2-2003-1":           "l_das2",
    "DAS2-fs3-2003-1":           "l_das2",
    "DAS2-fs4-2003-1":           "l_das2",
    "HPC2N-2002-2":              "l_hpc2n",
    "HPC2N-2002-2.2-cln":        "l_hpc2n",
    "Intel-NetbatchA-2012-1":    "l_intel_netbatch",
    "Intel-NetbatchB-2012-1":    "l_intel_netbatch",
    "Intel-NetbatchC-2012-1":    "l_intel_netbatch",
    "Intel-NetbatchD-2012-1":    "l_intel_netbatch",
    "KIT-FH2-2016-1":            "l_kit_fh2",
    "KTH-SP2-1996-2":            "l_kth_sp2",
    "KTH-SP2-1996-2.1-cln":      "l_kth_sp2",
    "LANL-CM5-1994-4":           "l_lanl_cm5",
    "LANL-CM5-1994-4.1-cln":     "l_lanl_cm5",
    "LANL-O2K-1999-2":           "l_lanl_o2k",
    "LCG-2005-1":                "l_lcg",
    "LLNL-Atlas-2006-2":         "l_llnl_atlas",
    "LLNL-Atlas-2006-2.1-cln":   "l_llnl_atlas",
    "LLNL-T3D-1996-2":           "l_llnl_t3d",
    "LLNL-Thunder-2007-1":       "l_llnl_thunder",
    "LLNL-Thunder-2007-1.1-cln": "l_llnl_thunder",
    "LLNL-uBGL-2006-2":          "l_llnl_ubgl",
    "LPC-EGEE-2004-1":           "l_lpc",
    "LPC-EGEE-2004-1.2-cln":     "l_lpc",
    "METACENTRUM-2009-2":        "l_metacentrum",
    "METACENTRUM-2013-1":        "l_metacentrum2",
    "METACENTRUM-2013-3":        "l_metacentrum2",
    "NASA-iPSC-1993-3":          "l_nasa_ipsc",
    "NASA-iPSC-1993-3.1-cln":    "l_nasa_ipsc",
    "OSC-Clust-2000-3":          "l_osc",
    "OSC-Clust-2000-3.1-cln":    "l_osc",
    "PIK-IPLEX-2009-1":          "l_pik_iplex",
    "RICC-2010-1":               "l_ricc",
    "RICC-2010-2":               "l_ricc",
    "Sandia-Ross-2001-1":        "l_sandia_ross",
    "Sandia-Ross-2001-1.1-cln":  "l_sandia_ross",
    "SDSC-BLUE-2000-4":          "l_sdsc_blue",
    "SDSC-BLUE-2000-4.2-cln":    "l_sdsc_blue",
    "SDSC-DS-2004-2":            "l_sdsc_ds",
    "SDSC-DS-2004-2.1-cln":      "l_sdsc_ds",
    "SDSC-Par-1995-3":           "l_sdsc_par",
    "SDSC-Par-1995-3.1-cln":     "l_sdsc_par",
    "SDSC-Par-1996-3":           "l_sdsc_par",
    "SDSC-Par-1996-3.1-cln":     "l_sdsc_par",
    "SDSC-SP2-1998-4":           "l_sdsc_sp2",
    "SDSC-SP2-1998-4.2-cln":     "l_sdsc_sp2",
    "SHARCNET-2005-2":           "l_sharcnet",
    "SHARCNET-Whale-2006-2":     "l_sharcnet",
    "UniLu-Gaia-2014-1":         "l_unilu_gaia",
    "UniLu-Gaia-2014-2":         "l_unilu_gaia",
}


def is_gzip(data):
    """True if data is a .gz file (they all start with these two bytes)."""
    return data[:2] == b"\x1f\x8b"


def fetch_python(url):
    """Download url with Python. Return the bytes, or None if it fails."""
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            return response.read()
    except OSError as error:
        print(f"  failed: {error}")
        return None


def fetch_curl(url):
    """Download url with the system's curl command (curl.exe on Windows).

    Return the bytes, or None if curl is missing or the download fails.
    """
    curl = shutil.which("curl") or shutil.which("curl.exe")
    if not curl:
        print("  failed: curl is not installed")
        return None
    result = subprocess.run([curl, "--silent", "--show-error", "--fail",
                             "--location", "--max-time", "300", url],
                            capture_output=True)
    if result.returncode != 0:
        print(f"  failed: {result.stderr.decode(errors='replace').strip()}")
        return None
    return result.stdout


def download(name):
    """Download a log into traces/ (if not already there) and return its path.

    Tries, in order: the archive with Python, the archive with curl, and the
    Wayback Machine's copy. If all fail, prints a link to download by hand.
    """
    path = f"traces/{name}.swf.gz"
    if os.path.exists(path):
        return path

    file = f"{LOGS[name]}/{name}.swf.gz"
    attempts = [
        ("archive (Python)", fetch_python, ARCHIVE + file),
        ("archive (curl)", fetch_curl, ARCHIVE + file),
        ("Wayback Machine", fetch_python, WAYBACK + file),
    ]
    for label, fetch, url in attempts:
        print(f"downloading from {label}: {url}")
        data = fetch(url)
        if data is None:
            continue
        if not is_gzip(data):
            print("  failed: got a web page, not the log file")
            continue
        os.makedirs("traces", exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        return path

    raise SystemExit(
        f"\nCould not download {name} automatically. Download it in your browser:\n"
        f"  {ARCHIVE + file}\n"
        f"save it in traces/, then run:\n"
        f"  python3 pwa_data.py traces/{name}.swf.gz --sizes ...")


def read_run_times(path):
    opener = gzip.open if path.endswith(".gz") else open
    run_times = []
    with opener(path, "rt") as f:
        for line in f:
            if line.startswith(";") or not line.strip():
                continue
            run_time = int(float(line.split()[3]))
            if run_time > 0:  # -1 means unknown
                run_times.append(run_time)
    return run_times


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("log", nargs="?", help="log name from --list, or a .swf/.swf.gz file")
    parser.add_argument("--list", action="store_true", help="show available logs")
    parser.add_argument("--sizes", type=int, nargs="+", default=[4, 6, 8, 10])
    parser.add_argument("--offset", type=int, default=0,
                        help="skip this many jobs first, to get a different slice")
    args = parser.parse_args()

    if args.list or not args.log:
        print(f"Available logs (from {LOGS_PAGE}):")
        for name in LOGS:
            print(f"  {name}")
        raise SystemExit

    if os.path.exists(args.log):
        path = args.log
    elif args.log in LOGS:
        path = download(args.log)
    else:
        raise SystemExit(f"unknown log '{args.log}', see --list")

    run_times = read_run_times(path)
    print(f"{path}: {len(run_times)} usable jobs")
    log_name = os.path.basename(path).split(".swf")[0]

    os.makedirs("data", exist_ok=True)
    for n in args.sizes:
        jobs = run_times[args.offset:args.offset + n]
        if len(jobs) < n:
            print(f"not enough jobs for n={n}")
            continue
        out = f"data/pwa_{log_name}_n{n}_off{args.offset}.json"
        with open(out, "w") as f:
            json.dump({"n": n, "source": log_name, "offset": args.offset,
                       "jobs": jobs}, f)
        print(f"wrote {out}")
