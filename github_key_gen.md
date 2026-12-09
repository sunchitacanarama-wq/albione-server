# Guida Operativa: Generazione, Configurazione e Distribuzione Chiavi SSH con GitHub

| Documento | Versione | Destinazione | Riferimento Account |
| :--- | :--- | :--- | :--- |
| `github_key_gen.md` | 1.0.0 | Server ALBIONE / URANO | `sunchitacanarama@gmail.com` |

---

## 1. Introduzione e Principi Architetturali

La crittografia asimmetrica basata su chiavi **SSH (Secure Shell)** consente l'autenticazione sicura e senza password tra client (es. la workstation **URANO**) e repository remoti (**GitHub**), nonché tra workstation e server casalinghi (**ALBIONE**).

Una coppia di chiavi crittografiche è composta da due elementi matematicamente correlati:
1. **Chiave Privata** (`id_ed25519` o `albione_ed25519`): risiede **esclusivamente** sul dispositivo client originario. Non deve **mai** essere condivisa, inviata via rete o salvata su server condivisi.
2. **Chiave Pubblica** (`.pub`): può essere liberamente distribuita e caricata su GitHub o inserita nel file `authorized_keys` dei server remoti.

```
+------------------------------------+             +-----------------------------------------+
|     WORKSTATION LOCALE (URANO)     |             |              SERVIZI REMOTI             |
+------------------------------------+             +-----------------------------------------+
|                                    |             |                                         |
|  [ Chiave Privata: albione_ed25519 ]────────────>| GITHUB (github.com/settings/keys)       |
|  (Resta SEGRETA su URANO)          |             | Permette push/pull git senza password   |
|                                    |             |                                         |
|  [ Chiave Pubblica: .pub           ]────────────>| SERVER ALBIONE (192.168.1.252)          |
|  (Condivisibile)                   |             | Permette login remoto admin protetto    |
+------------------------------------+             +-----------------------------------------+
```

### Standard Crittografico: Perché Ed25519 rispetto a RSA
Per il progetto ALBIONE e per GitHub viene adottato esclusivamente l'algoritmo **Ed25519** (Edwards-curve Digital Signature Algorithm):
- **Sicurezza superiore**: basato su curve ellittiche a 256 bit, offre un livello di sicurezza equivalente a un RSA da oltre 3000 bit.
- **Performance e compattezza**: chiave di soli 68 caratteri, velocizza l'handshake SSH e riduce l'overhead su hardware a basso consumo (Mac Mini 2011).
- **Immunità ad attacchi side-channel**: resistente agli attacchi temporali di default.

---

## 2. Generazione della Coppia di Chiavi Ed25519

La chiave può essere generata sia su Windows (PowerShell) che su Linux/macOS.

### Su Windows (PowerShell - Workstation URANO)

1. Aprire PowerShell ed eseguire:
   ```powershell
   ssh-keygen -t ed25519 -C "sunchitacanarama@gmail.com" -f "$env:USERPROFILE\.ssh\github_ed25519"
   ```
2. Verrà richiesta una **passphrase**:
   - Per un utilizzo completamente automatizzato da script: premere due volte `Invio` (passphrase vuota).
   - Per la massima sicurezza su laptop o PC condivisi: inserire una passphrase di sblocco.

### Su Linux / macOS (ALBIONE o Terminale Unix)

```bash
ssh-keygen -t ed25519 -C "sunchitacanarama@gmail.com" -f ~/.ssh/github_ed25519
```

### File Generati nella cartella `.ssh/`
| File | Permessi Richiesti (Linux/Mac) | Contenuto / Funzione |
| :--- | :--- | :--- |
| `github_ed25519` | `chmod 600` | Chiave Privata segreta |
| `github_ed25519.pub` | `chmod 644` | Chiave Pubblica da caricare su GitHub |

---

## 3. Registrazione Account e Caricamento Chiave su GitHub

### Fase 1: Creazione Account GitHub (Se non già attivo)
1. Collegarsi al portale ufficiale [github.com/signup](https://github.com/signup).
2. Inserire l'indirizzo email: **`sunchitacanarama@gmail.com`**.
3. Definire una password robusta e scegliere un **username univoco** (es. `sunchitacanarama` o simile).
4. Risolvere la verifica visuale (anti-bot CAPTCHA) e confermare il codice numerico a 8 cifre inviato via email.

---

### Fase 2: Caricamento della Chiave Pubblica su GitHub

1. Visualizzare e copiare la chiave pubblica:
   - **Da Windows (PowerShell)**:
     ```powershell
     Get-Content "$env:USERPROFILE\.ssh\github_ed25519.pub"
     ```
   - **Da Linux / macOS**:
     ```bash
     cat ~/.ssh/github_ed25519.pub
     ```
   *(La stringa inizia con `ssh-ed25519 AAAA...` e termina con `sunchitacanarama@gmail.com`)*.

2. Effettuare il login su GitHub e navigare su:
   **[github.com/settings/keys](https://github.com/settings/keys)**
3. Cliccare sul pulsante verde **"New SSH key"** in alto a destra.
4. Compilare i campi richiesti:
   - **Title**: Nome descrittivo del dispositivo (es. `URANO-Workstation` o `Albione-Server`).
   - **Key type**: Selezionare `Authentication Key`.
   - **Key**: Incollare l'intera stringa della chiave pubblica copiata al punto 1.
5. Cliccare su **"Add SSH key"** e confermare con la password o l'autenticatore 2FA se richiesto.

---

## 4. Configurazione del Client SSH Locale (`~/.ssh/config`)

Per indicare a SSH di utilizzare automaticamente la nuova chiave quando ci si collega a GitHub, configurare il file `~/.ssh/config`.

### Configurazione su URANO (Windows: `C:\Users\dario\.ssh\config`)
Aggiungere il seguente blocco:

```ssh-config
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/github_ed25519
    StrictHostKeyChecking accept-new
```

---

## 5. Collaudo e Verifica della Connessione a GitHub

Per verificare che GitHub riconosca correttamente la chiave crittografica:

```bash
ssh -T git@github.com
```

### Esito Atteso a Schermo
Alla prima connessione verrà chiesto di verificare il fingerprint di GitHub (premere `yes`):
```text
Hi <tuo_username>! You've successfully authenticated, but GitHub does not provide shell access.
```
La comparsa di questo messaggio certifica che l'autenticazione asimmetrica è operativa al 100%.

---

## 6. Utilizzo di GitHub per Distribuire Chiavi ai Server (ALBIONE)

GitHub espone pubblicamente le chiavi SSH caricate sul proprio profilo all'URL standard:
```text
https://github.com/<tuo_username>.keys
```

Questo meccanismo permette di autorizzare istantaneamente un nuovo server Linux (come **ALBIONE**) a ricevere connessioni dalla tua workstation con un singolo comando da console:

```bash
# Esecuzione sul server ALBIONE (Mac Mini)
curl -sL https://github.com/<tuo_username>.keys >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

*In alternativa (sistemi Ubuntu/Debian)*:
```bash
sudo apt install -y ssh-import-id
ssh-import-id gh:<tuo_username>
```

---

## 7. Configurazione Git Locale (Identità Autore)

Per garantire che tutti i commit inviati a GitHub siano correttamente attribuiti all'utente `sunchitacanarama@gmail.com`:

```bash
git config --global user.name "Sunchita Canarama"
git config --global user.email "sunchitacanarama@gmail.com"
git config --global init.defaultBranch main
```

### Conversione di un Repository Locale da HTTPS a SSH
Se un repository clonato precedentemente chiede username e password (o Personal Access Token):
```bash
git remote set-url origin git@github.com:<tuo_username>/<nome_repo>.git
```

---

## 8. Guida al Troubleshooting (Errori Comuni)

| Errore Riscontrato | Causa | Soluzione |
| :--- | :--- | :--- |
| `Permission denied (publickey)` | Chiave non caricata su GitHub o file `config` errato | Verificare `ssh -vT git@github.com` e controllare che la chiave pubblica su GitHub corrisponda a quella in `.ssh/`. |
| `Bad permissions on ~/.ssh/id_*` (Linux) | Permessi della chiave privata troppo aperti | Eseguire `chmod 700 ~/.ssh && chmod 600 ~/.ssh/github_ed25519`. |
| Connessione bloccata da firewall / porta 22 | Il router o la rete blocca la porta 22 in uscita | Usare la porta 443 su `ssh.github.com` configurando in `~/.ssh/config`: `Port 443` e `HostName ssh.github.com`. |
