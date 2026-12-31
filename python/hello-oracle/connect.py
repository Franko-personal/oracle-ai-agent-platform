from pathlib import Path
import os

import oracledb

WALLET_DIR = str(Path.home() / ".oracle" / "agentfactorydb")

with oracledb.connect(
        user="logapp",
        password=os.environ["DB_PASSWORD"],
        dsn="agentfactorydb_tp",
        config_dir=WALLET_DIR,
        wallet_location=WALLET_DIR,
        wallet_password=os.environ["WALLET_PASSWORD"],
) as connection:
    with connection.cursor() as cursor:
        cursor.execute("SELECT user,sysdate +1 FROM dual")
        user, date = cursor.fetchone()
        print(f"Connected as {user} at {date}")
