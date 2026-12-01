# Практическая работа №4. IAM на Python

Вавилова Кристина Дмитриевна

Вариант 8. IT-компания

## Назначение файлов

- make_data.py — генерация исходных данных
- store.py — чтение и запись данных
- iam.py — создание логинов, паролей и учётных записей
- check_passwords.py — проверка парольной политики
- audit.py — аудит прав доступа
- fix.py — исправление нарушений
- logwatch.py — анализ журнала входов
- role_matrix.csv — матрица должностей и прав
- .gitignore — исключение служебных файлов из репозитория

## Порядок запуска

1. python make_data.py (вариант 8)
2. python check_passwords.py
3. python iam.py
4. python make_data.py (вариант 8)
5. python audit.py
6. python make_data.py (вариант 8)
7. python fix.py
8. python audit.py --after-fix
9. python logwatch.py