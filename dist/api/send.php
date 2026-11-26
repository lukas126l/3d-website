<?php
declare(strict_types=1);

header('Content-Type: application/json; charset=UTF-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

function field(string $name): string {
    $value = $_POST[$name] ?? '';
    return is_string($value) ? trim($value) : '';
}

$polish = field('lang') !== 'en';

function reply(int $status, string $pl, string $en): void {
    global $polish;
    http_response_code($status);
    echo json_encode(['ok' => $status < 400, 'message' => $polish ? $pl : $en], JSON_UNESCAPED_UNICODE);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    reply(405, 'Użyj formularza kontaktowego.', 'Use the contact form.');
}
if (field('website') !== '') {
    reply(422, 'Sprawdź pola formularza.', 'Check the form fields.');
}

$configFile = __DIR__ . '/config.local.php';
$config = is_file($configFile) ? require $configFile : [];
$recipient = $config['recipient'] ?? getenv('FORME_RECIPIENT') ?: 'lukasz.redecki+3dweb@gmail.com';
$sender = $config['sender'] ?? getenv('FORME_SENDER') ?: '';
if (!filter_var($recipient, FILTER_VALIDATE_EMAIL) || !filter_var($sender, FILTER_VALIDATE_EMAIL)
    || !function_exists('mail')) {
    reply(503, 'Wysyłka na tej stronie nie jest jeszcze skonfigurowana.', 'Message delivery is not configured on this site yet.');
}

$kind = field('kind');
$name = field('name');
$email = field('email');
$message = field('message');
$subjects = ['contact' => 'Kontakt', 'custom' => 'Własny projekt', 'enquiry' => 'Zapytanie o produkty'];
if (!isset($subjects[$kind]) || !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 254
    || strlen($name) > 400 || strlen($message) > 16000 || ($kind !== 'enquiry' && $message === '')) {
    reply(422, 'Sprawdź adres e-mail i pola formularza.', 'Check your email address and form fields.');
}

$productText = '';
if ($kind === 'enquiry') {
    $items = json_decode(field('products'), true);
    $catalog = json_decode((string) file_get_contents(__DIR__ . '/products.json'), true);
    if (!is_array($items) || count($items) < 1 || count($items) > count($catalog)) {
        reply(422, 'Dodaj produkty do zapytania.', 'Add products to the enquiry.');
    }
    foreach ($items as $id) {
        if (!is_string($id) || !isset($catalog[$id])) {
            reply(422, 'Na liście jest nieznany produkt.', 'The list contains an unknown product.');
        }
        $productText .= "\n- " . $catalog[$id];
    }
}

$fileContents = null;
$fileName = '';
$upload = $_FILES['attachment'] ?? null;
if ($kind === 'custom' && is_array($upload) && ($upload['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_NO_FILE) {
    if ($upload['error'] !== UPLOAD_ERR_OK || !is_uploaded_file($upload['tmp_name']) || $upload['size'] > 8 * 1024 * 1024) {
        reply(422, 'Załącznik nie został przesłany lub ma ponad 8 MB.', 'The attachment could not be uploaded or exceeds 8 MB.');
    }
    $extension = strtolower(pathinfo($upload['name'], PATHINFO_EXTENSION));
    if (!in_array($extension, ['jpg', 'jpeg', 'png', 'webp', 'pdf', 'stl', '3mf', 'step', 'stp'], true)) {
        reply(422, 'Ten typ załącznika nie jest obsługiwany.', 'This attachment type is not supported.');
    }
    $fileName = 'projekt.' . $extension;
    $fileContents = file_get_contents($upload['tmp_name']);
    if ($fileContents === false) {
        reply(422, 'Nie udało się odczytać załącznika.', 'The attachment could not be read.');
    }
}

$address = $_SERVER['REMOTE_ADDR'] ?? '';
$lockFile = sys_get_temp_dir() . '/forme-' . hash('sha256', __DIR__ . $address) . '.lock';
$lock = @fopen($lockFile, 'c+');
if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) {
    reply(429, 'Spróbuj ponownie za chwilę.', 'Please try again in a moment.');
}
if (time() - (int) stream_get_contents($lock) < 30) {
    reply(429, 'Poczekaj 30 sekund przed kolejną wiadomością.', 'Wait 30 seconds before sending another message.');
}

$subject = '=?UTF-8?B?' . base64_encode('FORME | ' . $subjects[$kind]) . '?=';
$body = "E-mail: $email\nImię: $name\nJęzyk: " . ($polish ? 'PL' : 'EN') . "\n";
if ($productText !== '') {
    $body .= "\nProdukty:" . $productText . "\n";
}
$body .= "\nWiadomość:\n$message\n";
$headers = "From: FORME <$sender>\r\nReply-To: $email\r\nMIME-Version: 1.0\r\n";
if ($fileContents === null) {
    $headers .= "Content-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64";
    $body = chunk_split(base64_encode($body));
} else {
    $boundary = bin2hex(random_bytes(18));
    $headers .= "Content-Type: multipart/mixed; boundary=\"$boundary\"";
    $body = "--$boundary\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n"
        . chunk_split(base64_encode($body))
        . "--$boundary\r\nContent-Type: application/octet-stream\r\nContent-Transfer-Encoding: base64\r\n"
        . "Content-Disposition: attachment; filename=\"$fileName\"\r\n\r\n"
        . chunk_split(base64_encode($fileContents)) . "--$boundary--\r\n";
}
if (!@mail($recipient, $subject, $body, $headers)) {
    reply(502, 'Serwer poczty nie przyjął wiadomości. Spróbuj później.', 'The mail server did not accept the message. Please try later.');
}
ftruncate($lock, 0);
rewind($lock);
fwrite($lock, (string) time());
fclose($lock);
reply(200, 'Wiadomość została wysłana.', 'Your message was sent.');
