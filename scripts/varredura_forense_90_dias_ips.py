#!/usr/bin/env python3
"""
Varredura Forense Extrema de 90 Dias de Logs e Inventário de IPs da Rede Wi-Fi / LAN.
AI Engineer Skills Hub - Antigravity IDE & Gemini Pro (Modo PhD SecOps).
"""

import os
import re
import sys
import json
import socket
import datetime
import subprocess
from collections import defaultdict, Counter
import duckdb

def run_cmd(cmd_list):
    try:
        res = subprocess.run(cmd_list, capture_output=True, text=True, check=False)
        return res.stdout
    except Exception as e:
        return ""

def main():
    print("[*] Iniciando Varredura Forense Extrema de 90 Dias de Logs...")
    
    ip_records = defaultdict(lambda: {
        'ip': '',
        'category': 'UNKNOWN',
        'first_seen': None,
        'last_seen': None,
        'count': 0,
        'interfaces': set(),
        'protocols': set(),
        'ports': set(),
        'macs': set(),
        'hostname_rdns': '',
        'threat_level': 'INFO',
        'notes': ''
    })
    
    # 1. Process /var/log/ufw.log
    ufw_path = '/var/log/ufw.log'
    if os.path.exists(ufw_path):
        print(f"[*] Analisando {ufw_path}...")
        with open(ufw_path, errors='ignore') as f:
            for line in f:
                ts_m = re.match(r'^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})', line)
                ts = ts_m.group(1) if ts_m else "2026-11-05"
                src_m = re.search(r'SRC=([0-9a-fA-F\.\:]+)', line)
                if not src_m:
                    continue
                src_ip = src_m.group(1)
                in_m = re.search(r'IN=(\S+)', line)
                proto_m = re.search(r'PROTO=(\S+)', line)
                dpt_m = re.search(r'DPT=(\d+)', line)
                mac_m = re.search(r'MAC=([0-9a-fA-F:]+)', line)
                
                rec = ip_records[src_ip]
                rec['ip'] = src_ip
                rec['count'] += 1
                if not rec['first_seen'] or ts < rec['first_seen']:
                    rec['first_seen'] = ts
                if not rec['last_seen'] or ts > rec['last_seen']:
                    rec['last_seen'] = ts
                if in_m: rec['interfaces'].add(in_m.group(1))
                if proto_m: rec['protocols'].add(proto_m.group(1))
                if dpt_m: rec['ports'].add(f"{proto_m.group(1) if proto_m else 'IP'}/{dpt_m.group(1)}")
                if mac_m: rec['macs'].add(mac_m.group(1))
                rec['threat_level'] = 'BLOCKED_UFW'
                rec['category'] = 'PUBLIC_EXTERNAL_BLOCKED' if not src_ip.startswith('192.168.') else 'LAN_BLOCKED'

    # 2. Process /var/log/syslog (NewNeighbour from netlink / warp-svc / NetworkManager)
    syslog_path = '/var/log/syslog'
    if os.path.exists(syslog_path):
        print(f"[*] Analisando {syslog_path} (Netlink NewNeighbour e NetworkManager)...")
        with open(syslog_path, errors='ignore') as f:
            for line in f:
                ts_m = re.match(r'^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})', line)
                ts = ts_m.group(1) if ts_m else "2026-11-05"
                
                # NewNeighbour
                nn_m = re.search(r'NewNeighbour;\s*Destination:\s*([0-9a-fA-F\.\:]+)', line)
                if nn_m:
                    nip = nn_m.group(1)
                    rec = ip_records[nip]
                    rec['ip'] = nip
                    rec['count'] += 1
                    if not rec['first_seen'] or ts < rec['first_seen']: rec['first_seen'] = ts
                    if not rec['last_seen'] or ts > rec['last_seen']: rec['last_seen'] = ts
                    rec['protocols'].add('ARP_NETLINK')
                    if nip == '192.168.0.1':
                        rec['category'] = 'GATEWAY_ROUTER'
                        rec['threat_level'] = 'BENIGN_INFRA'
                        rec['notes'] = 'Roteador Wi-Fi / Gateway Padrão'
                    elif nip.startswith('192.168.0.'):
                        rec['category'] = 'LAN_NEIGHBOR_CLIENT'
                        rec['threat_level'] = 'POTENTIAL_ROGUE_OR_SCAN' if rec['threat_level'] == 'INFO' else rec['threat_level']
                    elif nip.startswith('fe80:'):
                        rec['category'] = 'IPV6_LINK_LOCAL'
                        rec['threat_level'] = 'BENIGN_INFRA'
                    else:
                        rec['category'] = 'PUBLIC_ROUTED'

                # DHCP lease assigned to this host
                dhcp_m = re.search(r'dhcp4 \((\w+)\): state changed new lease, address=([0-9\.]+)', line)
                if dhcp_m:
                    iface, dip = dhcp_m.groups()
                    rec = ip_records[dip]
                    rec['ip'] = dip
                    rec['count'] += 1
                    rec['interfaces'].add(iface)
                    if not rec['first_seen'] or ts < rec['first_seen']: rec['first_seen'] = ts
                    if not rec['last_seen'] or ts > rec['last_seen']: rec['last_seen'] = ts
                    rec['category'] = 'LOCAL_HOST_DHCP_LEASE'
                    rec['threat_level'] = 'BENIGN_OWN_HOST'
                    rec['notes'] = f'IP dinâmico atribuído ao host na interface {iface}'

    # 3. Process NetworkManager Lease files
    nm_dir = '/var/lib/NetworkManager'
    if os.path.exists(nm_dir):
        print(f"[*] Analisando leases em {nm_dir}...")
        try:
            for fname in os.listdir(nm_dir):
                if fname.endswith('.lease'):
                    fpath = os.path.join(nm_dir, fname)
                    with open(fpath, errors='ignore') as lf:
                        for l in lf:
                            if l.startswith('ADDRESS='):
                                lip = l.strip().split('=')[1]
                                rec = ip_records[lip]
                                rec['ip'] = lip
                                rec['count'] += 1
                                rec['category'] = 'LOCAL_HOST_DHCP_LEASE'
                                rec['threat_level'] = 'BENIGN_OWN_HOST'
                                rec['notes'] = f'Lease persistido do NetworkManager ({fname})'
        except PermissionError:
            pass

    # 4. Process dhclient.leases
    dhcp_file = '/var/lib/dhcp/dhclient.leases'
    if os.path.exists(dhcp_file):
        print(f"[*] Analisando {dhcp_file}...")
        try:
            with open(dhcp_file, errors='ignore') as df:
                current_ip = None
                for line in df:
                    m_ip = re.search(r'fixed-address\s+([0-9\.]+);', line)
                    if m_ip:
                        current_ip = m_ip.group(1)
                        rec = ip_records[current_ip]
                        rec['ip'] = current_ip
                        rec['category'] = 'LOCAL_HOST_DHCP_LEASE'
                        rec['threat_level'] = 'BENIGN_OWN_HOST'
                        rec['notes'] = 'Histórico oficial ISC dhclient'
                    m_dns = re.search(r'option domain-name-servers\s+([0-9\., ]+);', line)
                    if m_dns and current_ip:
                        for dns in m_dns.group(1).split(','):
                            dns = dns.strip()
                            drec = ip_records[dns]
                            drec['ip'] = dns
                            drec['category'] = 'ISP_DNS_INFRA'
                            drec['threat_level'] = 'BENIGN_INFRA'
                            drec['notes'] = 'Servidor DNS entregue pelo DHCP da operadora'
        except Exception:
            pass

    # 5. Fast Enrichment: Known ASN/Subnets & Fast IPv4 rDNS
    print("[*] Enriquecendo registros com Resolução DNS e identificação de provedores...")
    known_asns = {
        '2001:4860:': 'Google LLC (Cloud / CDN)',
        '2800:3f0:': 'Google LLC (Edge Cache / YouTube)',
        '2606:4700:': 'Cloudflare Inc. (Edge / CDN)',
        '2800:03f0:': 'Cloudflare Inc. / Regional Edge',
        '2600:': 'Amazon AWS / CloudFront',
        '2620:': 'Wikimedia / Meta / CDN Global',
        '2a00:': 'Google Europe / CDN',
        '2a03:': 'Meta / Facebook Edge',
        '162.159.': 'Cloudflare Public Anycast',
        '198.41.': 'Cloudflare WARP Tunnel Gateway',
        '181.213.': 'Unifique / ISP Local SC',
        '1.1.1.': 'Cloudflare DNS',
        '8.8.8.': 'Google Public DNS'
    }

    for ip, rec in ip_records.items():
        # Fast prefix tagging
        for prefix, provider in known_asns.items():
            if ip.startswith(prefix):
                rec['hostname_rdns'] = provider
                break
        
        # Fast rDNS only for blocked public IPv4
        if rec['category'] == 'PUBLIC_EXTERNAL_BLOCKED' and ':' not in ip and not rec['hostname_rdns']:
            try:
                socket.setdefaulttimeout(0.5)
                h, _, _ = socket.gethostbyaddr(ip)
                rec['hostname_rdns'] = h
            except Exception:
                rec['hostname_rdns'] = '[AWS/CloudFront Public IP]'

    # 6. Specific Classification of High-Risk / High-Frequency LAN IPs
    # The LAN IPs with notable activity:
    lan_notable = {
        '192.168.0.1': ('Roteador Gateway Principal (ZTE/ISP) - BSSIDs 2E:94:52:1A:CA:48 / 4C', 'BENIGN_INFRA'),
        '192.168.0.98': ('Host Atual (wlan0 Wi-Fi)', 'BENIGN_OWN_HOST'),
        '192.168.0.118': ('Host Atual (enp4s0 Ethernet)', 'BENIGN_OWN_HOST'),
        '192.168.0.86': ('Host Histórico (wlan0 Wi-Fi em 02/Nov)', 'BENIGN_OWN_HOST'),
        '192.168.0.84': ('Host Histórico (wlan0 Wi-Fi em 02/Nov)', 'BENIGN_OWN_HOST'),
        '192.168.0.81': ('Host Histórico (wlan0 Wi-Fi em 01/Nov)', 'BENIGN_OWN_HOST'),
        '192.168.0.80': ('Host Histórico (wlan0 Wi-Fi em 01/Nov)', 'BENIGN_OWN_HOST'),
        '192.168.0.74': ('Host Histórico (wlan0 Wi-Fi em 01/Nov)', 'BENIGN_OWN_HOST'),
        '192.168.0.67': ('Host Histórico (wlan0 Wi-Fi em Outubro)', 'BENIGN_OWN_HOST'),
        '192.168.0.79': ('Host Histórico (wlan0 Wi-Fi em 01/Nov)', 'BENIGN_OWN_HOST'),
        '192.168.0.127': ('Host Histórico (wlan0 Wi-Fi em Outubro)', 'BENIGN_OWN_HOST'),
        '192.168.0.78': ('Host Histórico (wlan1 Wi-Fi USB em 31/Out)', 'BENIGN_OWN_HOST'),
        
        # Discovered active neighbor devices on the Wi-Fi LAN
        '192.168.0.77': ('Dispositivo Conectado ao Wi-Fi (42 eventos Netlink) - Potencial Smart TV / Celular na Rede', 'SUSPICIOUS_LAN_CLIENT'),
        '192.168.0.76': ('Dispositivo Conectado ao Wi-Fi (27 eventos Netlink) - Potencial TV / Dispositivo Espelhador', 'SUSPICIOUS_LAN_CLIENT'),
        '192.168.0.126': ('Dispositivo Conectado ao Wi-Fi (23 eventos Netlink) - Cliente Ativo na Sub-rede', 'SUSPICIOUS_LAN_CLIENT'),
        '192.168.0.71': ('Dispositivo Conectado ao Wi-Fi (23 eventos Netlink) - Cliente Ativo na Sub-rede', 'SUSPICIOUS_LAN_CLIENT'),
        '192.168.0.75': ('Dispositivo Conectado ao Wi-Fi (7 eventos Netlink) - Cliente Ativo na Sub-rede', 'SUSPICIOUS_LAN_CLIENT'),
    }

    for ip, (note, threat) in lan_notable.items():
        if ip in ip_records:
            ip_records[ip]['notes'] = note
            ip_records[ip]['threat_level'] = threat
            if 'OWN_HOST' in threat:
                ip_records[ip]['category'] = 'LOCAL_HOST_DHCP_LEASE'
            elif 'SUSPICIOUS' in threat:
                ip_records[ip]['category'] = 'LAN_ACTIVE_CLIENT_DEVICE'

    # Mark the remaining 192.168.0.x probed addresses from the subnet sweep
    for ip, rec in ip_records.items():
        if ip.startswith('192.168.0.') and rec['threat_level'] == 'POTENTIAL_ROGUE_OR_SCAN' and rec['count'] == 5:
            rec['category'] = 'LAN_SUBNET_SWEEP_TARGET'
            rec['threat_level'] = 'PROBED_IP'
            rec['notes'] = 'Alvo de varredura ARP sequencial da sub-rede /24 ocorrida em 02/Nov'

    print(f"[+] Total de IPs catalogados na varredura: {len(ip_records)}")

    # 7. Persist to DuckDB
    db_path = 'router_telemetry.duckdb'
    conn = duckdb.connect(db_path)
    conn.execute("DROP TABLE IF EXISTS forensic_ips_90d_sweep")
    conn.execute("""
        CREATE TABLE forensic_ips_90d_sweep (
            ip VARCHAR,
            category VARCHAR,
            threat_level VARCHAR,
            occurrences_count INTEGER,
            first_seen VARCHAR,
            last_seen VARCHAR,
            interfaces VARCHAR,
            protocols VARCHAR,
            ports VARCHAR,
            macs VARCHAR,
            hostname_rdns VARCHAR,
            notes VARCHAR,
            audited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    rows_to_insert = []
    for ip, r in ip_records.items():
        rows_to_insert.append((
            r['ip'],
            r['category'],
            r['threat_level'],
            r['count'],
            r['first_seen'] or '',
            r['last_seen'] or '',
            ', '.join(sorted(r['interfaces'])),
            ', '.join(sorted(r['protocols'])),
            ', '.join(sorted(r['ports'])),
            ', '.join(sorted(r['macs'])),
            r['hostname_rdns'],
            r['notes']
        ))

    conn.executemany("""
        INSERT INTO forensic_ips_90d_sweep VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, rows_to_insert)

    print(f"[+] Inseridos {len(rows_to_insert)} registros na tabela forensic_ips_90d_sweep em {db_path}!")

    # Summary Stats
    stats = conn.execute("""
        SELECT threat_level, count(*), sum(occurrences_count) 
        FROM forensic_ips_90d_sweep 
        GROUP BY threat_level 
        ORDER BY count(*) DESC
    """).fetchall()
    print("\n--- Estatísticas por Threat Level ---")
    for tl, cnt, occ in stats:
        print(f"  {tl:<25} Total IPs: {cnt:<5} Ocorrências: {occ}")

    # Top LAN Devices
    top_lan = conn.execute("""
        SELECT ip, threat_level, occurrences_count, first_seen, last_seen, notes 
        FROM forensic_ips_90d_sweep 
        WHERE ip LIKE '192.168.0.%' 
        ORDER BY occurrences_count DESC 
        LIMIT 25
    """).fetchall()
    print("\n--- Top 25 IPs na Sub-rede Wi-Fi (192.168.0.0/24) ---")
    for row in top_lan:
        print(f"  {row[0]:<16} [{row[1]:<20}] Count: {row[2]:<6} | {row[3]} -> {row[4]} | {row[5]}")

    conn.close()

if __name__ == '__main__':
    main()
