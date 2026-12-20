## Rule Providers for Clash / mihomo / OpenWrt, iOS, Windows, Linux, Android
Aplikasi yang digunakan:
- [Clash for Windows](https://github.com/Fndroid/clash_for_windows_pkg/releases)
    
    aplikasi Clash untuk Windows OS.

- [Clash for Linux](https://github.com/Kr328/clash-tun-for-linux)
    
    aplikasi Clash untuk Linux OS.
    
- [Clash for Android](https://github.com/Kr328/ClashForAndroid)
    
    aplikasi Clash untuk Android OS.
   
- [Surfboard for Android](https://getsurfboard.com)
    
    aplikasi seperti Shadowrocket (menggunakan config Shadowrocket) untuk Android OS.
    
- [OpenClash for OpenWrt](https://github.com/vernesong/OpenClash)
    
    aplikasi Clash ini sudah jelas untuk OpenWrt.
    
- [Stash for iOS](https://apps.apple.com/us/app/stash-rule-based-proxy/id1596063349)
    
    aplikasi ini UI nya bagus, bisa menggunakan config dan rule dari OpenClash. Tapi UI yang bagus dapat menyebabkan baterai iOS lebih boros.

- [Shadowrocket for iOS](https://apps.apple.com/us/app/shadowrocket/id932747118)
    
    aplikasi ini UI nya simple jadi tidak terlalu boros baterai, tapi butuh penyesuaian jika menggunakan config dari OpenClash/Stash. Beberapa contoh konfigurasinya bisa di lihat di [contoh config.conf Shadowrocket](shadowrocket/README.md), untuk rule providernya bisa [dilihat disini](shadowrocket/).
    
---

Repository ini berisi rule provider dari beberapa sumber yang sering dipakai di Indonesia, digunakan untuk pisah trafik koneksi. Rule yang tersedia saat ini bisa [dilihat disini](rule_provider/)

> HARAP MEMBACA DAN MEMAHAMI TIAP BARIS YANG ADA, AGAR KESALAHAN SEPELE BISA DIATASI SENDIRI !

## Sumber yang bisa diedit dan file MRS otomatis

File `.yaml` lama sudah diganti dengan format MRS (`*.mrs`) untuk mihomo (Clash Meta). Sumber yang bisa diedit ada di folder [`rule_provider/`](rule_provider/) dalam format `.txt` (satu rule per baris, komentar diawali `#`).

Format MRS hanya mendukung aturan `DOMAIN` / `DOMAIN-SUFFIX` (`behavior: domain`) dan `IP-CIDR` / `IP-CIDR6` (`behavior: ipcidr`). Aturan yang tidak didukung MRS tetap berupa teks biasa dengan `behavior: classical`, dipisah berdasarkan jenisnya agar jelas:

Setiap kali file `rule_provider/*.txt` diubah (misalnya menambah atau menghapus domain), workflow GitHub Actions `.github/workflows/build-mrs.yml` otomatis membangun ulang dan meng-commit:

- `rule_provider/<nama>.mrs` — aturan `DOMAIN` dan `DOMAIN-SUFFIX` (`behavior: domain`, `format: mrs`)
- `rule_provider/<nama>_ipcidr.mrs` — aturan `IP-CIDR` / `IP-CIDR6` (`behavior: ipcidr`, `format: mrs`)
- `rule_provider_ports/<nama>.txt` — aturan `DST-PORT` (`behavior: classical`, `format: text`)
- `rule_provider_keywords/<nama>.txt` — aturan `DOMAIN-KEYWORD` (`behavior: classical`, `format: text`)

Edit hanya file sumber di `rule_provider/*.txt`; jangan edit file `.mrs`, `rule_provider_ports/`, atau `rule_provider_keywords/`.

MRS adalah file biner. Untuk melihat daftar domain di dalamnya, decode kembali dengan mihomo:

```
mihomo convert-ruleset domain mrs rule_provider/Social_WhatsApp.mrs Social_WhatsApp.txt
```

Di hasil decode, `+.example.com` berarti `example.com` dan semua subdomain (setara `DOMAIN-SUFFIX`), sedangkan `example.com` hanya exact match. Anda juga bisa langsung membaca file sumber `rule_provider/*.txt`.

## Cara Pakai
1. Ubah file **`config.yaml`** yang kamu punya.
2. Salin script dibawah ini, lalu letakkan di bawah barisan **`proxy_groups`** (baris dibawah ini hanya contoh, selebihnya silahkan improvisasi sendiri)

    ```
    # Rule Providers
    # Check time conversion here https://www.timecalculator.net/hours-to-seconds
    rule-providers:
      Social_WhatsApp:
        type: http
        behavior: domain
        format: mrs
        path: "./rule_provider/Social_WhatsApp.mrs"
        url: https://raw.githubusercontent.com/hillz2/clashrules/main/rule_provider/Social_WhatsApp.mrs
        interval: 28800 # Update rules every 8 hours
      Social_WhatsApp_Ports:
        type: http
        behavior: classical
        format: text
        path: "./rule_provider_ports/Social_WhatsApp.txt"
        url: https://raw.githubusercontent.com/hillz2/clashrules/main/rule_provider_ports/Social_WhatsApp.txt
        interval: 28800 # Update rules every 8 hours
      Commerce_DANA:
        type: http
        behavior: domain
        format: mrs
        path: "./rule_provider/Commerce_DANA.mrs"
        url: https://raw.githubusercontent.com/hillz2/clashrules/main/rule_provider/Commerce_DANA.mrs
        interval: 28800 # Update rules every 8 hours
      Commerce_DANA_Domain_Keywords:
        type: http
        behavior: classical
        format: text
        path: "./rule_provider_keywords/Commerce_DANA.txt"
        url: https://raw.githubusercontent.com/hillz2/clashrules/main/rule_provider_keywords/Commerce_DANA.txt
        interval: 28800 # Update rules every 8 hours
    rules:
    # Rules before match global
    - RULE-SET,Social_WhatsApp,DIRECT
    - RULE-SET,Social_WhatsApp_Ports,DIRECT
    - RULE-SET,Commerce_DANA,DIRECT
    - RULE-SET,Commerce_DANA_Domain_Keywords,DIRECT
    # Listen all connections to GLOBAL proxy
    - MATCH,GLOBAL
    ```

    Untuk daftar yang hanya berisi domain, cukup gunakan file `.mrs`-nya saja (`behavior: domain`, `format: mrs`). Untuk aturan port gunakan `rule_provider_ports/<nama>.txt` (`behavior: classical`, `format: text`); untuk domain keyword gunakan `rule_provider_keywords/<nama>.txt` (`behavior: classical`, `format: text`). Jika satu daftar punya keduanya, tambahkan kedua provider tersebut.

4. Buka **`OpenClash > Settings > General Settings`** lalu atur seperti contoh di bawah ini

    ![image](https://user-images.githubusercontent.com/20932301/174243963-ae34021c-570d-4847-b693-9ed733ae18b3.png)

5. Lalu tekan tombol **``ENABLE OPENCLASH``** di bagian bawah halaman Overview OpenClash

## Credits
- https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Clash
- https://github.com/zzzt27/clashBlock
- https://github.com/MasterWifiNetworkSolution/PLATINUM_OPENCLASH
- https://github.com/hillz2/openclash_adblock
- [Number Generator - textmechanic.com](https://textmechanic.com/text-tools/numeration-tools/generate-list-numbers/)
- [Number Generator - pinetools.com](https://pinetools.com/generate-list-numbers) this is better tool for number generation.
