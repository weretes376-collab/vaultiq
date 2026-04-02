from pyngrok import ngrok
import subprocess
import sys

# Abre el túnel público
public_url = ngrok.connect(8501)
print("=" * 50)
print("🚀 VaultIQ está disponible en internet!")
print(f"🌐 Tu link público: {public_url}")
print("=" * 50)
print("Comparte ese link con quien quieras")
print("Presiona Ctrl+C para detener")

# Lanza Streamlit
subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])