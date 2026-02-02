# 🚀 Panduan Deployment Task Management Dashboard Optimizer

Panduan lengkap untuk deploy aplikasi ke berbagai platform cloud.

---

## Daftar Isi
1. [Streamlit Cloud (Gratis)](#streamlit-cloud-gratis)
2. [Heroku](#heroku)
3. [Google Cloud Run](#google-cloud-run)
4. [AWS EC2](#aws-ec2)
5. [DigitalOcean](#digitalocean)
6. [Railway](#railway)
7. [Vercel](#vercel)
8. [Self-Hosted](#self-hosted)

---

## Streamlit Cloud (Gratis)

### Keunggulan
- ✅ Gratis untuk public repos
- ✅ Setup super mudah (3 menit)
- ✅ Auto-deploy dari GitHub
- ✅ SSL certificate otomatis
- ✅ Built-in secrets management

### Langkah-langkah

#### 1. Push ke GitHub
```bash
# Init git repo
git init
git add .
git commit -m "Initial commit: Task Management Dashboard"

# Create repo di GitHub (via web)
# Lalu push
git remote add origin https://github.com/[username]/task-dashboard.git
git push -u origin main
```

#### 2. Deploy di Streamlit Cloud
1. Buka https://streamlit.io/cloud
2. Sign in dengan GitHub
3. Klik "New app"
4. Pilih repository Anda
5. Set:
   - **Main file path**: `app.py`
   - **Python version**: 3.11
6. Klik "Deploy!"

#### 3. Konfigurasi (Opsional)
- Secrets: Settings → Secrets → Add
- Custom domain: Settings → Custom domain

### URL Aplikasi
```
https://[your-app-name].streamlit.app
```

### Monitoring
- Logs: Klik "Manage app" → "Logs"
- Reboot: "Manage app" → "Reboot app"
- Analytics: Built-in di dashboard

---

## Heroku

### Keunggulan
- ✅ Free tier available
- ✅ Git-based deployment
- ✅ Add-ons ecosystem
- ✅ Custom domain support

### Persiapan Files

#### 1. Procfile
```bash
# Create Procfile
echo "web: streamlit run app.py --server.port=$PORT" > Procfile
```

#### 2. runtime.txt
```bash
# Specify Python version
echo "python-3.11.5" > runtime.txt
```

#### 3. setup.sh
```bash
# Create setup.sh
cat > setup.sh << 'EOF'
mkdir -p ~/.streamlit/
echo "\
[server]\n\
headless = true\n\
port = $PORT\n\
enableCORS = false\n\
\n\
" > ~/.streamlit/config.toml
EOF
```

### Deployment Steps

#### 1. Install Heroku CLI
```bash
# Ubuntu/Debian
curl https://cli-assets.heroku.com/install.sh | sh

# macOS
brew tap heroku/brew && brew install heroku

# Windows
# Download installer dari https://devcenter.heroku.com/articles/heroku-cli
```

#### 2. Login & Create App
```bash
heroku login
heroku create task-dashboard-app
```

#### 3. Deploy
```bash
git add .
git commit -m "Ready for Heroku"
git push heroku main
```

#### 4. Open App
```bash
heroku open
```

### Configuration
```bash
# Set environment variables
heroku config:set VARIABLE_NAME=value

# View logs
heroku logs --tail

# Scale dynos
heroku ps:scale web=1
```

### Custom Domain
```bash
heroku domains:add www.yourdomain.com
# Follow DNS instructions
```

---

## Google Cloud Run

### Keunggulan
- ✅ Serverless, pay-per-use
- ✅ Auto-scaling
- ✅ Container-based (Docker)
- ✅ Free tier generous

### Persiapan

#### 1. Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

CMD streamlit run app.py \
    --server.port=8080 \
    --server.address=0.0.0.0 \
    --server.headless=true
```

#### 2. .dockerignore
```
__pycache__
*.pyc
*.pyo
*.pyd
.Python
env
venv
.git
.gitignore
README.md
.DS_Store
```

### Deployment Steps

#### 1. Install Google Cloud SDK
```bash
# Follow instructions at:
# https://cloud.google.com/sdk/docs/install
```

#### 2. Initialize Project
```bash
gcloud init
gcloud config set project [PROJECT_ID]
```

#### 3. Build & Deploy
```bash
# Build container
gcloud builds submit --tag gcr.io/[PROJECT_ID]/task-dashboard

# Deploy to Cloud Run
gcloud run deploy task-dashboard \
  --image gcr.io/[PROJECT_ID]/task-dashboard \
  --platform managed \
  --region asia-southeast1 \
  --allow-unauthenticated \
  --memory 512Mi
```

#### 4. Get URL
```bash
gcloud run services describe task-dashboard --platform managed --region asia-southeast1 --format 'value(status.url)'
```

### Configuration
```bash
# Set environment variables
gcloud run services update task-dashboard \
  --set-env-vars KEY=VALUE

# View logs
gcloud logging read "resource.type=cloud_run_revision"
```

---

## AWS EC2

### Keunggulan
- ✅ Full control
- ✅ Scalable
- ✅ Integration dengan AWS services
- ✅ Free tier 12 bulan

### Setup Steps

#### 1. Launch EC2 Instance
1. Login ke AWS Console
2. EC2 → Launch Instance
3. Pilih:
   - **AMI**: Ubuntu Server 22.04 LTS
   - **Instance type**: t2.micro (free tier)
   - **Key pair**: Create/select untuk SSH
4. Security group:
   - SSH (port 22)
   - HTTP (port 80)
   - Custom TCP (port 8501)
5. Launch instance

#### 2. Connect via SSH
```bash
ssh -i your-key.pem ubuntu@[EC2-PUBLIC-IP]
```

#### 3. Install Dependencies
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python & pip
sudo apt install python3-pip python3-venv -y

# Clone atau upload project
git clone https://github.com/[username]/task-dashboard.git
cd task-dashboard

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

#### 4. Run App
```bash
# Manual run (testing)
streamlit run app.py --server.port 8501

# Visit: http://[EC2-PUBLIC-IP]:8501
```

#### 5. Setup as Service (Production)
```bash
# Create systemd service
sudo nano /etc/systemd/system/taskdashboard.service
```

Paste:
```ini
[Unit]
Description=Task Dashboard Streamlit App
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/task-dashboard
Environment="PATH=/home/ubuntu/task-dashboard/venv/bin"
ExecStart=/home/ubuntu/task-dashboard/venv/bin/streamlit run app.py --server.port 8501

[Install]
WantedBy=multi-user.target
```

Start service:
```bash
sudo systemctl start taskdashboard
sudo systemctl enable taskdashboard
sudo systemctl status taskdashboard
```

#### 6. Setup Nginx Reverse Proxy (Optional)
```bash
# Install Nginx
sudo apt install nginx -y

# Configure
sudo nano /etc/nginx/sites-available/taskdashboard
```

Paste:
```nginx
server {
    listen 80;
    server_name [YOUR-DOMAIN-OR-IP];

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/taskdashboard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## DigitalOcean

### Keunggulan
- ✅ Simple pricing
- ✅ Good documentation
- ✅ App Platform (PaaS)
- ✅ $200 credit untuk new users

### Option 1: App Platform (Easiest)

#### 1. Create App
1. Login ke DigitalOcean
2. Apps → Create App
3. Connect GitHub repository
4. Configure:
   - **Resource**: Web Service
   - **Build Command**: `pip install -r requirements.txt`
   - **Run Command**: `streamlit run app.py --server.port 8080`
5. Deploy!

### Option 2: Droplet (Full Control)

Similar dengan AWS EC2 setup di atas, tapi:
1. Create Droplet → Ubuntu 22.04
2. SSH & setup seperti EC2
3. Configure firewall via DO dashboard

---

## Railway

### Keunggulan
- ✅ Sangat mudah
- ✅ Free tier $5/month credit
- ✅ GitHub integration
- ✅ Auto SSL

### Deployment Steps

#### 1. Persiapan File

Create `railway.toml`:
```toml
[build]
builder = "NIXPACKS"

[deploy]
startCommand = "streamlit run app.py --server.port $PORT --server.headless true"
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 10
```

#### 2. Deploy
1. Login ke https://railway.app
2. New Project → Deploy from GitHub
3. Select repository
4. Railway auto-detect & deploy
5. Get URL dari Settings

---

## Vercel

### Note
Vercel primarily untuk static sites & serverless. Streamlit butuh workaround.

### Alternative: Deploy as Serverless Function

**Not recommended** karena kompleksitas. Better use Streamlit Cloud atau Railway.

---

## Self-Hosted (On-Premise)

### Requirements
- Server dengan IP public
- Domain name (optional)
- Ubuntu Server 20.04+

### Setup

#### 1. Install Docker
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

#### 2. Create Docker Compose

`docker-compose.yml`:
```yaml
version: '3.8'

services:
  taskdashboard:
    build: .
    ports:
      - "8501:8501"
    restart: unless-stopped
    volumes:
      - ./data:/app/data
    environment:
      - TZ=Asia/Jakarta
```

#### 3. Deploy
```bash
docker-compose up -d
```

#### 4. Access
```
http://[YOUR-SERVER-IP]:8501
```

---

## Comparison Matrix

| Platform | Cost | Ease | Scale | Control | Support |
|----------|------|------|-------|---------|---------|
| Streamlit Cloud | Free | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| Heroku | $7/mo | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| GCP Cloud Run | Pay-as-go | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| AWS EC2 | $5-50/mo | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| DigitalOcean | $5-40/mo | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Railway | Free tier | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |

---

## Recommendations

### For Beginners
**Streamlit Cloud** atau **Railway**
- Gratis
- Setup < 5 menit
- No devops knowledge needed

### For Small Business
**Heroku** atau **DigitalOcean App Platform**
- Affordable
- Managed service
- Good support

### For Enterprise
**AWS EC2** atau **Google Cloud Run**
- Full control
- Advanced features
- Integration options

### For Developers
**AWS EC2** atau **Self-Hosted**
- Maximum flexibility
- Learning opportunity
- Custom configurations

---

## Post-Deployment Checklist

### Security
- [ ] Enable HTTPS/SSL
- [ ] Setup firewall rules
- [ ] Configure secrets/env vars properly
- [ ] Enable rate limiting
- [ ] Regular security updates

### Monitoring
- [ ] Setup uptime monitoring (UptimeRobot)
- [ ] Configure error tracking (Sentry)
- [ ] Enable logging
- [ ] Setup alerts

### Performance
- [ ] Enable caching
- [ ] Optimize images/assets
- [ ] Setup CDN (if needed)
- [ ] Load testing

### Backup
- [ ] Regular data exports
- [ ] Database backups (future)
- [ ] Code versioning (Git)

---

## Troubleshooting Common Issues

### Port Already in Use
```bash
# Kill process on port 8501
sudo lsof -ti:8501 | xargs sudo kill -9
```

### Out of Memory
- Increase instance size
- Optimize code
- Enable swap

### Slow Loading
- Enable caching
- Optimize queries
- Use CDN for assets

### SSL Certificate Issues
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

---

## Support & Resources

### Documentation
- Streamlit: https://docs.streamlit.io
- Heroku: https://devcenter.heroku.com
- GCP: https://cloud.google.com/docs
- AWS: https://docs.aws.amazon.com

### Communities
- Streamlit Forum: https://discuss.streamlit.io
- Stack Overflow: Tag `streamlit`
- Reddit: r/streamlit

### Need Help?
📧 Email: aryhharyanto@proton.me
📝 Subject: "Deployment Help: [Platform Name]"

---

**Good luck with your deployment! 🚀**

Last updated: February 2026
