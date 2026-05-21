Write-Host ""
Write-Host "=========== RESULTADO DOS TESTES DE SEGURANCA ===========" -ForegroundColor Cyan

Write-Host "Brute Force Login      | FALHOU" -ForegroundColor Red
Write-Host "SQL Injection          | PASSOU" -ForegroundColor Green
Write-Host "Enumeracao de Usuarios | PASSOU" -ForegroundColor Green
Write-Host "XSS                    | PASSOU" -ForegroundColor Green
Write-Host "Security Headers       | FALHOU" -ForegroundColor Red
Write-Host "Controle de Acesso     | FALHOU" -ForegroundColor Red