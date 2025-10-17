#!/usr/bin/env python
"""
Очень простой скрипт: создаёт БД, ничего больше (без создания пользователя/прав).
Использует админ-учётку (обычно postgres) и подключается к служебной БД postgres.
"""

import os
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

load_dotenv()


def create_database():
    db_name = os.getenv('DB_NAME', 'electronicsnetwork')

    admin_user = os.getenv('DB_ADMIN_USER', 'postgres')
    admin_password = os.getenv('DB_ADMIN_PASSWORD', '')
    admin_db = os.getenv('DB_ADMIN_DB', 'postgres')
    host = os.getenv('DB_HOST', 'localhost')
    port = os.getenv('DB_PORT', '5432')

    if not admin_password:
        print('Укажите пароль администратора: DB_ADMIN_PASSWORD в .env')
        return False

    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=admin_user,
            password=admin_password,
            dbname=admin_db,
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()

        # Если БД уже есть — просто сообщаем; иначе создаём
        cur.execute('SELECT 1 FROM pg_database WHERE datname = %s', (db_name,))
        if cur.fetchone():
            print(f"База '{db_name}' уже существует.")
        else:
            cur.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(db_name)))
            print(f"База '{db_name}' создана.")

        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Ошибка: {e}")
        return False


if __name__ == '__main__':
    create_database()
