# Upload bot to server
scp -P 22 -i ~/.ssh/id_rsa -r birthdayCountdown/* deploy-user@your-server.example.com:~/telegram-bot/
