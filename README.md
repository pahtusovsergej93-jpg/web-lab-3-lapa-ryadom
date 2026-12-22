# Лапа рядом · ЛР №3

Вариант 20. Сайт ветеринарной клиники на Django 5.2 и PostgreSQL 16. Клиент ищет услуги, добавляет их в корзину, записывает питомца и оставляет отзыв. Администратор подтверждает заявки и публикует отзывы.

## Локальный запуск в PowerShell

Установите Python 3.12 и PostgreSQL. На локальном сервере PostgreSQL с портом 5432 создайте роль clinic с правом входа и собственным паролем, затем пустую базу clinic с владельцем clinic. Из корня проекта выполните команды в одном окне PowerShell.

~~~powershell
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = .venv/Scripts/python.exe -c "import secrets; print(secrets.token_urlsafe(64))"
$env:PGPASSWORD = [System.Net.NetworkCredential]::new('',(Read-Host 'Пароль PostgreSQL' -AsSecureString)).Password
.venv/Scripts/python.exe manage.py migrate
.venv/Scripts/python.exe manage.py shell -c "import seed"
.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8031 --insecure
~~~

Откройте [сайт](http://127.0.0.1:8031/) или [панель управления](http://127.0.0.1:8031/admin/). При первой загрузке каталога seed.py создаёт локальный файл ADMIN.txt. Не публикуйте его. Параметр --insecure используется только для локальной раздачи статики при DEBUG=False.

В репозитории хранятся исходники и миграции. В отличие от автономной сборки для Windows здесь параметры подключения задаются через окружение. Файлы базы данных и готовая среда запуска в репозиторий не входят.
