import time, json, threading
from scapy.all import sniff, IP, TCP, UDP
from collections import defaultdict
import requests, os

SERVER_URL = "http://127.0.0.1:8080/predict"
FEATURE_ORDER_PATH = os.path.join("..","..","artifacts","feature_order.json")
SCALER_PARAMS_PATH = os.path.join("..","..","artifacts","scaler_params.json")

flows = {}
lock = threading.Lock()
FLOW_TIMEOUT = 30
EXPORT_INTERVAL = 5

with open(FEATURE_ORDER_PATH) as f:
    FEATURE_ORDER = json.load(f)

def now_ts():
    return time.time()

def add_packet(pkt):
    if not IP in pkt:
        return
    ip = pkt[IP]
    proto = None
    src_port = 0
    dst_port = 0
    if TCP in pkt:
        proto = 'TCP'
        src_port = pkt[TCP].sport
        dst_port = pkt[TCP].dport
    elif UDP in pkt:
        proto = 'UDP'
        src_port = pkt[UDP].sport
        dst_port = pkt[UDP].dport
    else:
        proto = str(ip.proto)
    key = (ip.src, src_port, ip.dst, dst_port, proto)
    t = now_ts()
    with lock:
        if key not in flows:
            flows[key] = {
                'start': t,
                'last': t,
                'total_fwd_packets': 0,
                'total_bwd_packets': 0,
                'total_fwd_bytes': 0,
                'total_bwd_bytes': 0,
                'pkt_lengths': [],
                'src': ip.src,
                'dst': ip.dst,
                'proto': proto,
                'src_port': src_port,
                'dst_port': dst_port
            }
        f = flows[key]
        f['last'] = t
        l = len(pkt)
        f['pkt_lengths'].append(l)
        f['total_fwd_packets'] += 1
        f['total_fwd_bytes'] += l

def expire_and_export():
    while True:
        time.sleep(EXPORT_INTERVAL)
        now = now_ts()
        to_export = []
        with lock:
            keys = list(flows.keys())
            for k in keys:
                f = flows[k]
                if now - f['last'] > FLOW_TIMEOUT:
                    to_export.append((k, flows.pop(k)))
        for k, f in to_export:
            duration = f['last'] - f['start']
            tot_fwd_pkts = f['total_fwd_packets']
            tot_bwd_pkts = f['total_bwd_packets']
            tot_fwd_bytes = f['total_fwd_bytes']
            tot_bwd_bytes = f['total_bwd_bytes']
            total_len = tot_fwd_bytes + tot_bwd_bytes
            mean_pkt_len = sum(f['pkt_lengths'])/len(f['pkt_lengths']) if f['pkt_lengths'] else 0
            pkt_rate = (tot_fwd_pkts + tot_bwd_pkts) / duration if duration>0 else 0

            flow_features = {feat: 0.0 for feat in FEATURE_ORDER}
            mapping = {
                'Flow Duration': duration,
                'Tot Fwd Packets': tot_fwd_pkts,
                'Tot Bwd Packets': tot_bwd_pkts,
                'Total Length of Fwd Packets': tot_fwd_bytes,
                'Total Length of Bwd Packets': tot_bwd_bytes,
                'Total Length': total_len,
                'Mean Packet Length': mean_pkt_len,
                'Packet Rate': pkt_rate
            }
            for kfeat, v in mapping.items():
                if kfeat in flow_features:
                    flow_features[kfeat] = float(v)
            try:
                requests.post(SERVER_URL, json={'data': flow_features}, timeout=5)
            except Exception as e:
                print("Failed to POST:", e)

def start_sniff(interface=None):
    t = threading.Thread(target=expire_and_export, daemon=True)
    t.start()
    sniff(iface=interface, prn=add_packet, store=False)

if __name__ == "__main__":
    print("Starting flow agent (requires root). Ctrl-C to stop.")
    start_sniff(interface=None)
