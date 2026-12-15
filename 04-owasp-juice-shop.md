# 04 — OWASP Top 10 no Juice Shop

## Objetivo
Testar falhas de aplicação web no OWASP Juice Shop (alvo de treino propositalmente
vulnerável) e documentar como cada uma é corrigida.

Ambiente:
```bash
sudo docker run -d -p 3000:3000 bkimminich/juice-shop
# alvo: http://localhost:3000
```

---

## 1. SQL Injection — bypass de login (A03: Injection)

O login monta uma consulta colando a entrada do usuário sem tratamento. Entrada
no campo de email:

```
' OR 1=1--
```

A consulta vira:
```sql
SELECT * FROM users WHERE email = '' OR 1=1--' AND password = '...'
```
- `'` fecha a string e escapa para a lógica da consulta
- `OR 1=1` sempre verdadeiro → retorna todos os usuários
- `--` comenta o resto → a senha nem é verificada

Resultado: login como o primeiro usuário (admin), sem saber a senha.
Para mirar um usuário específico: `admin@juice-sh.op'--`.

---

## 2. SQL Injection — vazamento de dados (UNION)

A busca de produtos também é vulnerável. Um `'` solto gera erro de SQL na tela
(SQLITE_ERROR) — confirmação da falha e **vazamento de info em mensagem de erro**.

Técnica UNION (precisa do mesmo nº de colunas da consulta original — aqui, 10):
```
/rest/products/search?q=x')) UNION SELECT 1,email,password,4,5,6,7,8,9,10 FROM Users--
```

Resultado: vazamento da tabela inteira — 25 contas com email e hash de senha.

---

## 3. Falha de criptografia (A02: Cryptographic Failures)

Os hashes vazados tinham 32 caracteres hex = **MD5 sem salt** (fraco).
Quebrados com John the Ripper em menos de 1 segundo (>1.000.000 tentativas/s):

```bash
echo '0192023a7bbd73250516f069df18b500' > hash_admin.txt
john --format=raw-md5 --wordlist=/usr/share/wordlists/rockyou.txt hash_admin.txt
# resultado: admin123
```

---

## 4. XSS — Cross-Site Scripting (A03: Injection)

Mesma ideia do SQLi, mas o "idioma" é JavaScript rodando no navegador da vítima.

**DOM/Refletido (funcionou)** — na busca:
```html
<iframe src="javascript:alert('xss')">
```
Dispara um alerta = código do atacante executou na página. No refletido, o
payload vive no **link**, enviado à vítima para ela clicar.

**Armazenado (barrado nesta versão)** — payload salvo em endereço e em review
apareceu como **texto escapado**, sem executar. Demonstra a defesa funcionando:
nem todo campo que aceita um script é explorável.

### Tipos de XSS
- **Refletido** — payload no link, executa em quem clica
- **Armazenado** — salvo no site, executa em todos que abrem a página (pior)
- **DOM** — ocorre todo no navegador, sem o servidor participar

---

## Kill chain completa
As falhas se encadeiam: SQLi (vaza hashes) → hash fraco (quebra fácil) → senha
fraca (está na wordlist). Três falhas empilhadas; corrigir **qualquer uma**
quebraria a cadeia.

---

## Defesas (web)
- **SQLi:** consultas parametrizadas (prepared statements) — separar código de
  dados; nunca concatenar entrada do usuário no SQL.
- **XSS:** output encoding/escaping (o framework escapa por padrão); sanitização
  (DOMPurify); CSP (Content-Security-Policy) como rede de segurança.
- **Criptografia:** hash forte com salt (bcrypt/argon2), nunca MD5.
- **Geral:** nunca confiar na entrada do usuário; menor privilégio; não vazar
  detalhes técnicos em mensagens de erro.
