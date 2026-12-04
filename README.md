# Pracownia stolarska

Strona wizytówka dla stolarza wykonującego meble na wymiar: realizacje, usługi, opinie klientów oraz formularz zapytania z wyborem terminu pomiaru.

Demo: https://kuriozum.bieda.it/pracownia-stolarska/

![Strona główna](docs/strona.png)

## Funkcjonalności

- Galeria realizacji z podziałem na kategorie
- Lista usług z cenami orientacyjnymi
- Opinie klientów i średnia ocena
- Formularz zapytania z załącznikiem (wysyłany e-mailem, niezapisywany na serwerze)
- Rezerwacja terminu pomiaru z dostępnych godzin
- Kalendarz pomiarów w formacie .ics do subskrypcji w telefonie
- Szybki kontakt: telefon, e-mail, WhatsApp
- Pięć motywów graficznych do wyboru
- Polityka prywatności uzupełniana danymi firmy
- Automatyczne usuwanie starych zapytań: komenda `delete_old_inquiries` usuwa zgłoszenia starsze niż `INQUIRY_RETENTION_DAYS` (domyślnie 12 miesięcy) i jest przeznaczona do uruchamiania z crona

## Panel administracyjny

Strona jest konfigurowalna, przygotowana jako gotowe rozwiązanie dla stolarzy. Całą treść zmienia się w panelu, bez ingerencji w kod:

- dane firmy: nazwa, NIP, adres, godziny pracy, telefon, e-mail, WhatsApp
- linki do Facebooka, Instagrama i Map Google
- zdjęcie główne, zdjęcie właściciela, tekst „O mnie”, liczba realizacji i lata gwarancji
- motyw graficzny strony
- usługi i realizacje ze zdjęciami, kolejność i widoczność
- godziny pracy, dni wolne, długość pomiaru, przerwa na dojazd i zakres rezerwacji
- zapytania od klientów ze statusem realizacji

![Panel administracyjny](docs/panel.png)

## Stos

- Backend: Python 3.13, Django 6.1, Django REST Framework, PostgreSQL 18
- Frontend: HTML, CSS, JavaScript (ES modules), bez etapu budowania
- Uruchomienie: Docker Compose, gunicorn, nginx

## Struktura

```
backend/
  config/      ustawienia i routing
  core/        dane firmy i ustawienia strony (SiteConfig)
  portfolio/   realizacje i usługi
  booking/     zapytania, terminy pomiarów, kalendarz .ics
  */tests/     testy każdej aplikacji (pytest)
  tests/       testy panelu administracyjnego
  e2e/         testy formularza w przeglądarce (Playwright)
frontend/      strona statyczna, motywy w css/themes/
dev_server.py  lokalny serwer: frontend i API pod jednym adresem
```

## Zmienne środowiskowe

Konfiguracja serwera jest w pliku `.env`, wzór w `.env.example`.

| Zmienna | Opis |
| --- | --- |
| `DJANGO_SECRET_KEY` | klucz aplikacji |
| `DJANGO_DEBUG` | tryb debugowania, na produkcji `False` |
| `DJANGO_ALLOWED_HOSTS` | domeny, pod którymi działa strona |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | zaufane adresy dla formularzy, np. `https://example.com` |
| `DJANGO_SCRIPT_NAME` | ścieżka, gdy strona działa w podkatalogu domeny |
| `DJANGO_NUM_PROXIES` | liczba serwerów pośredniczących przed aplikacją |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | dostęp do bazy danych |
| `DEFAULT_FROM_EMAIL` | nadawca wiadomości |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS` | serwer SMTP |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | logowanie do SMTP |
| `INQUIRY_RETENTION_DAYS` | po ilu dniach usuwać zapytania (domyślnie 365) |

## Testy

Ponad 80 testów w pytest:

- **jednostkowe** (`test_models.py`, `test_slots.py`, `test_ical.py`, `test_commands.py`): wyznaczanie wolnych terminów, kalendarz .ics, przetwarzanie zdjęć, walidacja danych, usuwanie starych zapytań
- **API** (`test_api.py`, `test_admin.py`): formularz zapytania, wysyłka e-maili, rezerwacje, realizacje, usługi, ustawienia strony, panel administracyjny
- **end-to-end** (`e2e/test_inquiry_form.py`, Playwright): wysłanie formularza w przeglądarce, łącznie z obsługą błędów

## Licencja

Wszelkie prawa zastrzeżone. Kod jest udostępniony wyłącznie do wglądu.
