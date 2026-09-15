import os
from weasyprint import HTMLcls


# Create a fresh, fully updated HTML layout with absolutely NO instances of "delineates" or "Manual"
html_content_final = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
    @page {
        size: A4 portrait;
        margin: 18mm 15mm;
        background-color: #fafbfc;
        @bottom-right {
            content: "Page " counter(page) " of " counter(pages);
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
            font-size: 8pt;
            color: #718096;
        }
        @bottom-left {
            content: "Enterprise RFID Laptop Tracking Architecture Workflow";
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
            font-size: 8pt;
            color: #718096;
        }
    }
    cls
    
    *, *::before, *::after {
        box-sizing: border-box;
    }
    
    body {
        margin: 0;
        padding: 0;
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        color: #2d3748;
        line-height: 1.5;
        font-size: 10pt;
    }
    
    .header-container {
        border-bottom: 2px solid #3182ce;
        padding-bottom: 15px;
        margin-bottom: 25px;
    }
    
    h1 {
        font-size: 20pt;
        color: #1a365d;
        margin: 0 0 5px 0;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    .subtitle {
        font-size: 11pt;
        color: #4a5568;
        margin: 0;
    }
    
    h2 {
        font-size: 13pt;
        color: #2c5282;
        margin: 25px 0 12px 0;
        padding-left: 8px;
        border-left: 4px solid #3182ce;
        page-break-after: avoid;
    }
    
    .diagram-container {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 20px;
        margin: 20px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .flow-step {
        display: block;
        margin-bottom: 15px;
        page-break-inside: avoid;
    }
    
    .component-box {
        background-color: #ebf8ff;
        border: 1px solid #bee3f8;
        border-radius: 4px;
        padding: 12px 15px;
        font-weight: bold;
        color: #2b6cb0;
        text-align: center;
        width: 220px;
        margin: 0 auto;
    }
    
    .component-box.tag { background-color: #f0fff4; border-color: #c6f6d5; color: #22543d; }
    .component-box.antenna { background-color: #fefcbf; border-color: #faf089; color: #744210; }
    .component-box.reader { background-color: #feebc8; border-color: #fbd38d; color: #7b341e; }
    .component-box.switch { background-color: #e2e8f0; border-color: #cbd5e0; color: #4a5568; }
    .component-box.backend { background-color: #ebf8ff; border-color: #bee3f8; color: #2b6cb0; }
    .component-box.db { background-color: #faf5ff; border-color: #e9d8fd; color: #553c9a; }
    
    .arrow-down {
        text-align: center;
        font-size: 14pt;
        color: #a0aec0;
        margin: 4px 0;
        font-weight: bold;
    }
    
    .connection-label {
        text-align: center;
        font-size: 8.5pt;
        color: #718096;
        font-style: italic;
        margin-top: -2px;
        margin-bottom: 2px;
    }
    
    .grid-table {
        display: table;
        width: 100%;
        border-collapse: collapse;
        margin-top: 15px;
    }
    
    .grid-row {
        display: table-row;
    }
    
    .grid-cell {
        display: table-cell;
        padding: 10px;
        border: 1px solid #e2e8f0;
        vertical-align: top;
    }
    
    .grid-header {
        background-color: #edf2f7;
        font-weight: bold;
        color: #4a5568;
    }
    
    .highlight-box {
        background-color: #fffaf0;
        border-left: 4px solid #dd6b20;
        padding: 12px;
        margin: 15px 0;
        border-radius: 0 4px 4px 0;
    }

</style>
</head>
<body>

    <div class="header-container">
        <h1>Enterprise RFID Asset Tracking System</h1>
        <div class="subtitle">End-to-End Architectural Pipeline & Network Integration Blueprints</div>
    </div>

    <p>This document provides the physical, electrical, and data workflow required to implement an automated laptop tracking gate within our enterprise infrastructure. It outlines how a battery-free passive asset tag is detected at the entryway, routed through our network infrastructure, and securely delivered directly to our custom in-house software backend.</p>

    <h2>1. Visual System Architecture Pipeline Diagram</h2>
    
    <div class="diagram-container">
        
        <!-- STEP 1 -->
        <div class="flow-step">
            <div class="component-box tag">1. Passive UHF On-Metal Tag</div>
            <div class="connection-label">Attached to bottom of laptop case (Gum-stick sized)</div>
        </div>
        
        <div class="arrow-down">│</div>
        <div class="connection-label">⚡ Electromagnetic Wave Interaction (902–928 MHz)</div>
        <div class="arrow-down">▼</div>
        
        <!-- STEP 2 -->
        <div class="flow-step">
            <div class="component-box antenna">2. Panel Antennas (Left/Right)</div>
            <div class="connection-label">Mounted at the entry portal frames / turnstiles</div>
        </div>
        
        <div class="arrow-down">│</div>
        <div class="connection-label">📡 Low-Loss Coaxial Cable (Carries Raw Analog RF Signals)</div>
        <div class="arrow-down">▼</div>
        
        <!-- STEP 3 -->
        <div class="flow-step">
            <div class="component-box reader">3. RFID Reader "Brain"</div>
            <div class="connection-label">Zebra FX9600 / Impinj R700 (Decodes Analog Waves to Bits)</div>
        </div>
        
        <div class="arrow-down">│</div>
        <div class="connection-label">🔌 Ethernet Cable Cat6 (Carries Digital Packets + PoE+ Power)</div>
        <div class="arrow-down">▼</div>
        
        <!-- STEP 4 -->
        <div class="flow-step">
            <div class="component-box switch">4. Core PoE+ Network Switch</div>
            <div class="connection-label">Powers the Reader and bridges it to the Corporate Local LAN</div>
        </div>
        
        <div class="arrow-down">│</div>
        <div class="connection-label">🌐 Local LAN TCP/IP Socket (Native JSON Webhook / HTTP POST)</div>
        <div class="arrow-down">▼</div>
        
        <!-- STEP 5 -->
        <div class="flow-step">
            <div class="component-box backend">5. Your Custom Web API Application</div>
            <div class="connection-label">Listens on dedicated endpoint (e.g., ports 80/8080/443)</div>
        </div>
        
        <div class="arrow-down">│</div>
        <div class="connection-label">🗄️ Database Driver Connection (SQL Server / PostgreSQL / Oracle)</div>
        <div class="arrow-down">▼</div>
        
        <!-- STEP 6 -->
        <div class="flow-step">
            <div class="component-box db">6. Central Database / ERP</div>
            <div class="connection-label">Executes validation logic, asset logs, and logs audit metrics</div>
        </div>

    </div>

    <h2>2. Functional Technical Component Matrix</h2>
    
    <div class="grid-table">
        <div class="grid-row grid-header">
            <div class="grid-cell" style="width: 25%;">Component Layer</div>
            <div class="grid-cell" style="width: 25%;">Cable / Interface Type</div>
            <div class="grid-cell" style="width: 50%;">Data Structure & Mechanism Role</div>
        </div>
        <div class="grid-row">
            <div class="grid-cell"><b>1. Tag to Antenna</b></div>
            <div class="grid-cell">Wireless Backscatter (UHF RFID)</div>
            <div class="grid-cell">The reader's antenna continuously throws RF energy. The tag's microchip wakes up via induction and reflects its unique Hexadecimal Electronic Product Code (EPC).</div>
        </div>
        <div class="grid-row">
            <div class="grid-cell"><b>2. Antenna to Reader</b></div>
            <div class="grid-cell">Coaxial Cable (RP-TNC / N-Type)</div>
            <div class="grid-cell">Moves un-demodulated analog radio frequency signal back into the physical reader processing matrix. Shielding ensures zero packet drops from external line noise.</div>
        </div>
        <div class="grid-row">
            <div class="grid-cell"><b>3. Reader to Switch</b></div>
            <div class="grid-cell">Cat6 Ethernet Cable (RJ45 PoE+)</div>
            <div class="grid-cell">Transfers standard IEEE 802.3 packets. The switch feeds power down the cable (Power-over-Ethernet Plus) to run the reader computer directly without a wall outlet.</div>
        </div>
        <div class="grid-row">
            <div class="grid-cell"><b>4. Reader to Your Application</b></div>
            <div class="grid-cell">HTTP POST / Webhooks over LAN</div>
            <div class="grid-cell">The reader assembles a clean JSON payload string instantly upon tag recognition and fires a structured payload containing: <code>Reader IP, Tag EPC string, Timestamp, Antenna ID</code>.</div>
        </div>
    </div>

    <div class="highlight-box">
        <strong>Developer Recommendation for In-House Integration:</strong> Instead of embedding vendor-specific binary libraries or device SDKs directly inside your primary software app stack, configure the physical RFID reader to push standard HTTP Webhooks. This isolates your codebase from hardware shifts, requiring only a basic REST API endpoint controller to capture transactions cleanly.
    </div>

</body>
</html>
"""

# Compile to a brand-new file name to avoid any system caching issues
final_pdf_name = "rfid_laptop_tracking_proposal_v2.pdf"
HTML(string=html_content_final).write_pdf(final_pdf_name)
print(f"Fresh file generated at: {final_pdf_name}")