import subprocess
import re
import csv
import json
from datetime import datetime
from pathlib import Path
from statistics import pstdev

# Windows ping lines contain: "time=12ms" or "time<1ms"
RTT_RE = re.compile(r"time[=<]\s*(\d+)\s*ms", re.IGNORECASE)

def load_hosts(filename: str) -> list[str]:
    hosts = []
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            hosts.append(line)
    return hosts

def ping_host_windows(host: str, count: int = 10, timeout_ms: int = 1000) -> dict:
    """
    Windows ping:
      -n <count> number of echo requests
      -w <timeout_ms> timeout per reply in ms
    """
    cmd = ["ping", "-n", str(count), "-w", str(timeout_ms), host]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    output = (proc.stdout or "") + "\n" + (proc.stderr or "")

    rtts = []
    for line in output.splitlines():
        m = RTT_RE.search(line)
        if m:
            rtts.append(float(m.group(1)))

    sent = count
    received = len(rtts)
    loss_percent = ((sent - received) / sent) * 100 if sent > 0 else 0

    return {
        "host": host,
        "sent": sent,
        "received": received,
        "loss_percent": round(loss_percent, 2),
        "rtts_ms": rtts,
        "raw_returncode": proc.returncode
    }

def compute_metrics(result: dict) -> dict:
    rtts = result["rtts_ms"]

    if rtts:
        result["rtt_min_ms"] = round(min(rtts), 2)
        result["rtt_avg_ms"] = round(sum(rtts) / len(rtts), 2)
        result["rtt_max_ms"] = round(max(rtts), 2)
        result["jitter_ms"] = round(pstdev(rtts), 2) if len(rtts) >= 2 else 0.0
    else:
        result["rtt_min_ms"] = None
        result["rtt_avg_ms"] = None
        result["rtt_max_ms"] = None
        result["jitter_ms"] = None

    return result

def save_reports(results: list[dict], out_dir: str = "reports") -> tuple[str, str]:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    json_path = str(Path(out_dir) / f"report_{ts}.json")
    csv_path = str(Path(out_dir) / f"report_{ts}.csv")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "generated_at": datetime.now().isoformat(),
                "results": results
            },
            f,
            indent=2
        )

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Host", "Sent", "Received", "Loss(%)", "MinRTT(ms)", "AvgRTT(ms)", "MaxRTT(ms)", "Jitter(ms)"])

        for r in results:
            writer.writerow([
                r["host"], r["sent"], r["received"], r["loss_percent"],
                r["rtt_min_ms"], r["rtt_avg_ms"], r["rtt_max_ms"], r["jitter_ms"]
            ])

    return json_path, csv_path

def main():
    hosts = load_hosts("hosts.txt")
    if not hosts:
        print("Aucun host dans hosts.txt")
        return

    results = []
    print("=== Network Performance Monitoring Tool (Windows) ===\n")

    for host in hosts:
        print(f"Test: {host} ...")
        raw = ping_host_windows(host, count=10, timeout_ms=1000)
        metrics = compute_metrics(raw)
        results.append(metrics)

    json_path, csv_path = save_reports(results)

    print("\n--- Resume ---")
    for r in results:
        print(f"{r['host']}: loss={r['loss_percent']}% | avg RTT={r['rtt_avg_ms']} ms | jitter={r['jitter_ms']} ms")

    print(f"\nRapport JSON: {json_path}")
    print(f"Rapport CSV : {csv_path}")

if __name__ == "__main__":
    main()