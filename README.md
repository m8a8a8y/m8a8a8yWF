# m8a8a8yWF - Advanced Penetration Testing Framework

**m8a8a8yWF** is a powerful Python-based penetration testing framework designed to streamline wireless and network attacks. It provides a browser-based dashboard to manage various attack modules, replacing multiple terminal windows with a centralized, real-time interface.

## 🚀 Features

*   **WiFi Scanner**: Sniffs for nearby access points, capturing SSID, BSSID, Channel, and Encryption details. Includes automatic channel hopping.
*   **Network Scanner**: Discovers hosts on the local network (IP, MAC, Hostname, Vendor) using Nmap.
*   **Deauthentication**: Forces devices to disconnect from a target WiFi network by flooding deauth frames.
*   **Evil Twin**: Creates a rogue Access Point (using `hostapd` and `dnsmasq`) to trick users into connecting.
*   **Man-in-the-Middle (MitM)**: Performs ARP Spoofing to intercept traffic between a target and the gateway, with basic packet sniffing.
*   **Vulnerability Scanner**: Leverages Nmap's Scripting Engine (NSE) to scan target hosts for known vulnerabilities.

## ⚠️ Disclaimer

**This tool is intended for authorized security testing and educational purposes only.**
Using this tool on networks or devices you do not have explicit permission to test is illegal. The developers are not responsible for any misuse or damage caused by this software.

## 🛠️ Prerequisites

To fully utilize all features, you need a Linux environment (Kali Linux recommended) with the following system tools installed:

*   `python3` (3.8+)
*   `aircrack-ng` suite (for monitor mode)
*   `nmap` (for scanning)
*   `hostapd` (for Evil Twin AP)
*   `dnsmasq` (for Evil Twin DHCP/DNS)
*   A wireless adapter that supports **Monitor Mode** and **Packet Injection**.

### Installation

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/your-repo/m8a8a8yWF.git
    cd m8a8a8yWF
    ```

2.  **Install Python Dependencies**:
    It is recommended to use a virtual environment.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r m8a8a8yWF/requirements.txt
    ```

## 🎮 Usage

1.  **Enable Monitor Mode**:
    Before running WiFi attacks, ensure your wireless interface is in monitor mode.
    ```bash
    sudo airmon-ng start wlan0
    # This will typically create an interface named wlan0mon
    ```

2.  **Run the Application**:
    Start the Flask server (needs root privileges for raw packet manipulation and system tools).
    ```bash
    sudo python3 m8a8a8yWF/app.py
    ```

3.  **Access the Dashboard**:
    Open your web browser and navigate to:
    `http://localhost:5000`

## 🛡️ Modules Overview

*   **WiFi Scanner**: Enter your monitor interface (e.g., `wlan0mon`) and click "Start Scan". Results update in real-time.
*   **Deauth**: Select a target network from the scanner or manually enter the Target MAC and Gateway MAC.
*   **Evil Twin**: Configure the SSID and Channel for your rogue AP. Ensure you have a secondary interface for internet access if needed.
*   **MitM**: Enter the Target IP and Gateway IP to start ARP spoofing. Packet logs will appear in the console box.
*   **Vuln Scan**: Enter a target IP to run Nmap vulnerability scripts.

## 🤝 Contributing

Contributions are welcome! Please fork the repository and submit a pull request.
