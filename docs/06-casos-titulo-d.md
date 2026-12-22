# 06. Caso: título D (`../ps1-title-d/`, 22/12/2026)

3D, corrida e arena, 20 carros, música em CD-DA. Segundo projeto no Windows, mesma máquina do título C. Situação: joga; **falta a conferência do usuário**.

| Item | Valor |
|---|---|
| Estrutura | motor no executável de boot; 5 módulos num arquivo de dados, dois pares dividindo endereço |
| Framework | `a4243da5` + 7 patches, OpenBIOS |
| Módulos | 5 em 66 s, com 6 processos |
| Desempenho | 59,9 vblanks/s, p99 de 18,7 a 18,9 ms, nenhuma falha de som em 16 min |

## Lições
1. **`git add psxrecomp` depois do checkout**, senão o `title.py add` tenta voltar ao commit mais novo e falha.
2. **`title.py add` usa até 8 jobs** se não receber `--jobs`.
3. **Módulos com mesmo arquivo, endereço e tamanho** paravam o `extract`: patch 7.
4. **Vídeo em executável separado, interpretado, roda a 41 fps** com falhas no som; nativo, a 59.
5. **Teste de resistência às cegas pode acabar em replay ou menu.** Conferir as capturas; o `resistencia.py` volta à partida sozinho (sequência de menus deste jogo: adaptar).