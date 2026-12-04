---
title: "[Dreamhack] php-1 Write-Up"
date: 2026-12-04 21:07:13 +0900
categories: [CTF / Wargame, Web Hacking]
tags: [dreamhack, web-hacking, writeup]
toc: true
---

## 문제

- URL: https://dreamhack.io/wargame/challenges/46
- PHP Back Office에서 LFI를 이용해 `/var/www/uploads/flag.php`의 플래그를 획득하는 문제다.

## 분석 및 풀이

`view.php`는 `file` 값에 `flag` 또는 `:`가 포함되면 접근을 거부한다. 반면 `index.php`는 `page`에 별도 필터링 없이 `.php`를 붙여 include한다.

```php
<?php
$file = $_GET['file']?$_GET['file']:'';
if(preg_match('/flag|:/i', $file)){
    exit('Permission denied');
}
echo file_get_contents($file);
?>
```

```php
<?php
include $_GET['page']?$_GET['page'].'.php':'main.php';
```

`index.php`를 직접 이용해 `php://filter/convert.base64-encode/resource=/var/www/uploads/flag`를 `page` 값으로 전달했다. 자동으로 `.php`가 붙으므로 값에는 확장자를 넣지 않는다. 응답의 Base64 문자열을 디코딩해 플래그를 확인했다.

### Flag (마우스를 올리면 확인 가능)

![Flag](/assets/img/posts/dreamhack-php-1/image10.png){: .flag-spoiler }
