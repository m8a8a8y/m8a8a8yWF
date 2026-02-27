document.addEventListener('DOMContentLoaded', () => {
    const socket = io();

    // Tab Navigation
    const tabs = document.querySelectorAll('.tab-btn');
    const contents = document.querySelectorAll('.tab-content');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            contents.forEach(c => c.classList.remove('active'));

            tab.classList.add('active');
            document.getElementById(tab.dataset.tab).classList.add('active');
        });
    });

    // WiFi Scanner
    const wifiResultsTable = document.querySelector('#wifi-results-table tbody');
    document.getElementById('start-wifi-scan-btn').addEventListener('click', () => {
        const iface = document.getElementById('wifi-interface').value;
        socket.emit('start_wifi_scan', { interface: iface });
    });
    document.getElementById('stop-wifi-scan-btn').addEventListener('click', () => {
        socket.emit('stop_wifi_scan');
    });

    socket.on('wifi_scan_results', (networks) => {
        wifiResultsTable.innerHTML = '';
        networks.forEach(net => {
            const row = wifiResultsTable.insertRow();

            // Use textContent for user data to prevent XSS
            const ssidCell = row.insertCell();
            ssidCell.textContent = net.ssid;

            const bssidCell = row.insertCell();
            bssidCell.textContent = net.bssid;

            const channelCell = row.insertCell();
            channelCell.textContent = net.channel;

            const cryptoCell = row.insertCell();
            cryptoCell.textContent = net.crypto.join(', ');

            const signalCell = row.insertCell();
            signalCell.textContent = net.signal;

            const actionCell = row.insertCell();
            const btn = document.createElement('button');
            btn.textContent = 'Select';
            btn.onclick = () => fillDeauth(net.bssid);
            actionCell.appendChild(btn);
        });
    });

    // Network Scanner
    const netResultsTable = document.querySelector('#network-results-table tbody');
    document.getElementById('start-network-scan-btn').addEventListener('click', () => {
        const target = document.getElementById('network-target').value;
        socket.emit('start_network_scan', { target: target });
    });

    socket.on('network_scan_results', (hosts) => {
        netResultsTable.innerHTML = '';
        if (hosts.error) {
            alert("Error: " + hosts.error);
            return;
        }
        hosts.forEach(host => {
            const row = netResultsTable.insertRow();

            const ipCell = row.insertCell();
            ipCell.textContent = host.ip;

            const hostCell = row.insertCell();
            hostCell.textContent = host.hostname;

            const macCell = row.insertCell();
            macCell.textContent = host.mac;

            const vendorCell = row.insertCell();
            vendorCell.textContent = host.vendor;

            const stateCell = row.insertCell();
            stateCell.textContent = host.state;

            const actionCell = row.insertCell();
            const btn = document.createElement('button');
            btn.textContent = 'Select';
            btn.onclick = () => fillMitM(host.ip, host.mac);
            actionCell.appendChild(btn);
        });
    });

    // Deauth
    document.getElementById('start-deauth-btn').addEventListener('click', () => {
        const target = document.getElementById('deauth-target').value;
        const gateway = document.getElementById('deauth-gateway').value;
        const iface = document.getElementById('deauth-interface').value;
        socket.emit('start_deauth', { target_mac: target, gateway_mac: gateway, interface: iface });
    });
    document.getElementById('stop-deauth-btn').addEventListener('click', () => {
        socket.emit('stop_deauth');
    });

    // Evil Twin
    document.getElementById('start-et-btn').addEventListener('click', () => {
        const ssid = document.getElementById('et-ssid').value;
        const channel = document.getElementById('et-channel').value;
        const iface = document.getElementById('et-interface').value;
        socket.emit('start_evil_twin', { ssid: ssid, channel: channel, interface: iface });
    });
    document.getElementById('stop-et-btn').addEventListener('click', () => {
        socket.emit('stop_evil_twin');
    });

    // MitM
    document.getElementById('start-mitm-btn').addEventListener('click', () => {
        const targetIp = document.getElementById('mitm-target-ip').value;
        const gatewayIp = document.getElementById('mitm-gateway-ip').value;
        const targetMac = document.getElementById('mitm-target-mac').value;
        const gatewayMac = document.getElementById('mitm-gateway-mac').value;
        const iface = document.getElementById('mitm-interface').value;
        socket.emit('start_mitm', {
            target_ip: targetIp,
            gateway_ip: gatewayIp,
            target_mac: targetMac,
            gateway_mac: gatewayMac,
            interface: iface
        });
    });
    document.getElementById('stop-mitm-btn').addEventListener('click', () => {
        socket.emit('stop_mitm');
    });

    const mitmLogs = document.getElementById('mitm-logs');
    socket.on('mitm_logs', (logs) => {
        mitmLogs.innerHTML = logs.join('<br>');
        mitmLogs.scrollTop = mitmLogs.scrollHeight;
    });

    // Vuln Scanner
    document.getElementById('start-vuln-scan-btn').addEventListener('click', () => {
        const target = document.getElementById('vuln-target').value;
        socket.emit('start_vuln_scan', { target_ip: target });
    });

    socket.on('vuln_scan_results', (results) => {
        document.getElementById('vuln-results').innerText = JSON.stringify(results, null, 4);
    });

    // Status Updates
    const statusBar = document.getElementById('status-message');
    socket.on('status_update', (data) => {
        statusBar.innerText = data.message;
        console.log("Status:", data.message);
    });

    socket.on('error', (data) => {
        alert("Error: " + data.message);
    });
});

// Helper Functions
function fillDeauth(bssid) {
    document.getElementById('deauth-target').value = "FF:FF:FF:FF:FF:FF"; // Broadcast
    document.getElementById('deauth-gateway').value = bssid;
    // Switch tab
    document.querySelector('[data-tab="deauth"]').click();
}

function fillMitM(ip, mac) {
    document.getElementById('mitm-target-ip').value = ip;
    document.getElementById('mitm-target-mac').value = mac;
    document.getElementById('vuln-target').value = ip; // Auto-fill vuln scanner too
    // Switch tab
    document.querySelector('[data-tab="mitm"]').click();
}
