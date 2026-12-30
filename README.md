# Stomatoloji Panel

Django layihəsi `config/`, tətbiq isə `clinic/` qovluğundadır. Əmrləri `manage.py` olan əsas qovluqda işlədin.

## Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Brauzerdə [http://127.0.0.1:8000/](http://127.0.0.1:8000/) ünvanını açın. Administrator paneli `/admin/` ünvanındadır. Pasiyent və materialları oradan əlavə edə bilərsiniz.

Virtual mühit yoxdursa, əvvəlcə onu yaradın və paketləri quraşdırın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Bu konfiqurasiya lokal inkişaf üçündür. İstehsal mühitində ayrıca Django parametrləri tələb olunur.
