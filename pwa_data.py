"""Turn a Parallel Workloads Archive log into job files in data/.

Usage:
    python3 pwa_data.py --list                          # show available logs
    python3 pwa_data.py CTC-SP2-1996-3.1-cln --sizes 4 6 8 10
    python3 pwa_data.py path/to/log.swf --sizes 4 6 8 10   # a file you already have

Given a log name from --list, the log is downloaded from the Wayback
Machine into traces/ (the archive's own site blocks scripts). Each line
of a log is one job with 18 numbers; the 4th is its run time in seconds.
Lines starting with ';' are comments. We keep only jobs with a run time
> 0 and take the first n of them (after --offset) for each size.
"""

import argparse
import gzip
import json
import os
import urllib.request

WAYBACK = ("https://web.archive.org/web/2023id_/"
           "https://www.cs.huji.ac.il/labs/parallel/workload/")

# Logs confirmed to download from the Wayback Machine.
# "-cln" logs are the archive's cleaned versions; prefer those.
LOGS = {
    "ANL-Intrepid-2009-1": "l_anl_int",
    "CEA-Curie-2011-1": "l_cea_curie",
    "CEA-Curie-2011-2": "l_cea_curie",
    "CEA-Curie-2011-2.1-cln": "l_cea_curie",
    "CIEMAT-Euler-2008-1": "l_ciemat_euler",
    "CTC-SP2-1995-2": "l_ctc_sp2",
    "CTC-SP2-1996-3": "l_ctc_sp2",
    "CTC-SP2-1996-3.1-cln": "l_ctc_sp2",
    "DAS2-fs0-2003-1": "l_das2",
    "DAS2-fs1-2003-1": "l_das2",
    "DAS2-fs2-2003-1": "l_das2",
    "DAS2-fs3-2003-1": "l_das2",
    "SDSC-SP2-1998-4.2-cln": "l_sdsc_sp2",
}


def download(name):
    """Download a log into traces/ (if not already there) and return its path."""
    path = f"traces/{name}.swf.gz"
    if not os.path.exists(path):
        os.makedirs("traces", exist_ok=True)
        url = f"{WAYBACK}{LOGS[name]}/{name}.swf.gz"
        print(f"downloading {url}")
        urllib.request.urlretrieve(url, path)
    return path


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
        print("Available logs:")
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
