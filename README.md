# FORME · Studio obiektów

Katalog akcesoriów 3D w wersjach polskiej i angielskiej. Zawiera 25 kart produktów, galerie, filtry, listę do jednego zapytania oraz formularze kontaktu i własnego projektu.

## Podgląd i wdrożenie

- Otwórz `dist/index.html`, żeby obejrzeć stronę. Do korzystania z listy zapytania między podstronami potrzebny jest wspólny adres HTTP. Możesz uruchomić lokalny podgląd poleceniem `python3 -m http.server 8000 --bind 127.0.0.1 --directory dist` i otworzyć `http://127.0.0.1:8000`.
- Na docelowy hosting wgraj **zawartość** `dist/` z zachowaniem katalogów. Katalog PL jest pod `katalog/`, a wersja EN pod `en/`.
- Strona działa na hostingu plików statycznych. Wysyłka z formularzy wymaga PHP 8 z działającym `mail()`. Na hostingu ustaw `FORME_SENDER` na adres nadawcy obsługiwany przez serwer pocztowy. Możesz też skopiować `dist/api/config.example.php` do `dist/api/config.local.php` i wpisać tam nadawcę. Adres docelowy to `lukasz.redecki+3dweb@gmail.com`. Opcjonalnie zmienisz go przez `FORME_RECIPIENT` lub klucz `recipient` pliku konfiguracji.
- Formularz własnego projektu obsługuje załącznik do 8 MB. Jeśli hosting stosuje niższe limity, ustaw `upload_max_filesize` na co najmniej `8M`, a `post_max_size` na co najmniej `10M`. Po konfiguracji sprawdź odbiór wiadomości na docelowym hostingu.
- Przed drukiem QR ustal stały adres witryny. Dla metadanych domeny i podglądów udostępniania uruchom ponownie generator z ustawionym `FORME_SITE_URL`, np. `FORME_SITE_URL=https://twoja-domena.pl python3 build.py`. Bez tego strona działa także w podkatalogu.

## Aktualizowanie treści

- `content/products.txt` zawiera opisy w dwóch językach, marki, kategorie i modele. Pierwsze pole jest identyfikatorem folderu użytym do utworzenia adresu produktu.
- `content/photos.json` zawiera kolejność zdjęć w galeriach. Pliki znajdują się w `dist/assets/photos/`. Pierwsze zdjęcie jest okładką karty produktu. Zaktualizuj też miniaturę `<slug>-thumb.jpg`, jeśli zmieniasz okładkę.
- W `content/reviews.json` możesz dodać dane z kolejnej platformy. Każdy wpis ma pola `source`, `score` (z oryginalną skalą), `count` (liczba ocen) i `date` (data odczytu w formacie RRRR-MM-DD). Opcjonalne są liczba ocen 5/5 (`five_star_count`), najczęstsze wyróżnienia (`highlights`) i wybrane oceny produktów (`examples`). Pusta lista ukrywa sekcję.
- Po edycji danych uruchom `python3 build.py` z katalogu projektu. Generator wymaga Pythona 3.9 lub nowszego i nie instaluje zależności. Do samego hostowania gotowych plików Python nie jest potrzebny.
