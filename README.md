# 📱 PhoneOSINT & EmailOSINT Dashboard

An advanced, Cyberpunk-themed OSINT (Open Source Intelligence) tool built with Python and Flask. It helps security researchers and ethical hackers perform reconnaissance on phone numbers and email addresses with a modern, neon-themed interface.

## ✨ Features
- **Phone OSINT:** Uses `phonsint` to find linked accounts on Microsoft, Amazon, Instagram, Facebook, etc., including public names and profile pictures.
- **Email OSINT:** Uses `holehe` to check registration status across 120+ platforms.
- **Cyberpunk UI:** A modern, neon-themed responsive dashboard built with pure CSS.
- **Audit Logging:** Keeps a local SQLite log of all queries for legal compliance and traceability.
- **Rate Limiting:** Built-in protection using `Flask-Limiter` to prevent abuse.

## ⚠️ Disclaimer
**This tool is for educational and authorized security research purposes only.** 
You must have explicit written authorization to test or query any phone number or email address. The developer is not responsible for any misuse or illegal activities.

## 🛠️ Prerequisites
Make sure you have **Python 3.8+** and **Git** installed on your system.

## 🚀 Installation & Setup (One-Click Copy)

Aap niche diye gaye saare commands ko ek saath copy karke apne terminal (CMD/Terminal/Kali) mein paste kar sakte hain:

```bash
# 1. Repository Clone karein aur folder mein jayein
git clone https://github.com/shakir310/phoneosint.git
cd phoneosint

# 2. Virtual Environment banayein (Windows/Linux ke liye alag commands hain, jo aapko chahiye wo use karein)
# Windows:
python -m venv venv
venv\Scripts\activate
# Linux / Kali Linux / macOS: (in 2 lines ko uncomment karein)
# python3 -m venv venv
# source venv/bin/activate

# 3. Dependencies Install karein
pip install flask flask-limiter phonsint holehe

# 4. Tool ko Run karein
python app.py
