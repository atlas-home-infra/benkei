#!/usr/bin/env python3
"""アドレス計画の CIDR を検査する（Python 標準ライブラリのみ。OS に依らず動く）。

使い方:
  python3 check_cidr.py [--within CIDR] [--peer name=CIDR] [--reserve N] name=CIDR ...
    --within   すべてのサブネットが収まるべき範囲（VPC・拠点の割当て等）。複数指定可
    --peer     接続先（VPN の相手・ピアリング先・拠点・自宅の LAN）の範囲。重複だけを検査する。複数指定可
    --reserve  サブネットごとに使えないアドレス数（例: AWS は 5、一般的な LAN は 2）。既定 2
出力: サブネットごとの利用可能数と、重複・範囲外のエラー。エラーがあれば exit 1。
"""
from __future__ import annotations

import argparse
import ipaddress
import sys
from itertools import combinations


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("subnets", nargs="+", help="name=CIDR")
    ap.add_argument("--within", action="append", default=[], help="収まるべき範囲")
    ap.add_argument("--peer", action="append", default=[], help="接続先の name=CIDR")
    ap.add_argument("--reserve", type=int, default=2, help="サブネットごとの予約数")
    args = ap.parse_args()

    nets, peers = [], []
    for is_peer, item in [(False, x) for x in args.subnets] + [(True, x) for x in args.peer]:
        name, sep, cidr = item.partition("=")
        if not sep:
            print(f"error: name=CIDR の形式で指定する: {item}", file=sys.stderr)
            return 2
        try:
            net = ipaddress.ip_network(cidr, strict=True)
        except ValueError as e:
            print(f"error: {name}: {e}", file=sys.stderr)
            return 2
        (peers if is_peer else nets).append((name, net))
    within = [ipaddress.ip_network(w, strict=True) for w in args.within]

    errors = []
    for (a, na), (b, nb) in combinations(nets + peers, 2):
        if na.version == nb.version and na.overlaps(nb):
            errors.append(f"{a}（{na}）と {b}（{nb}）が重複している")
    for name, net in nets:
        if within and not any(net.version == w.version and net.subnet_of(w) for w in within):
            errors.append(f"{name}（{net}）が {', '.join(map(str, within))} の外にある")
        usable = max(net.num_addresses - args.reserve, 0)
        print(f"{name}: {net}  利用可能 {usable}")
    for w in within:
        used = sum(n.num_addresses for _, n in nets if n.version == w.version and n.subnet_of(w))
        print(f"範囲 {w}: 割当て {used}/{w.num_addresses}（{used * 100 // w.num_addresses}%）")
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
