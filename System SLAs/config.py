# config.py
from redminelib import Redmine

# Configure aqui seus dados do Redmine
REDMINE_URL = 'https://pma.youcast.net.br/'
API_KEY = 'befd2c9a80d3a78a7791820e82c063aa490f98ea'
redmine = Redmine(REDMINE_URL, key=API_KEY)