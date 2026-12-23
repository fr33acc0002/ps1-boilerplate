# 06. Caso: título D (`../ps1-title-d/`, 22/12/2026)

3D, corrida e arena, 20 carros, música em CD-DA. Segundo projeto no Windows, mesma máquina do título C. Situação: joga; **falta a conferência do usuário**.

| Item | Valor |
|---|---|
| Estrutura | motor no executável de boot; 5 módulos num arquivo de dados, dois pares dividindo endereço |
| Framework | `a4243da5` + 8 patches, `recomp-ui` `ca9e3028` + 1, OpenBIOS |
| Módulos | 5 em 66 s, com 6 processos |
| Desempenho | 59,9 vblanks/s, p99 de 18,7 a 18,9 ms, nenhuma falha de som em 16 min |
| Widescreen | 16:9 a 59,93 e 21:9 a 60,03 vblanks/s, sem vsync, 20 s cada |

## Lições
1. **`git add psxrecomp` depois do checkout**, senão o `title.py add` tenta voltar ao commit mais novo e falha.
2. **`title.py add` usa até 8 jobs** se não receber `--jobs`.
3. **Módulos com mesmo arquivo, endereço e tamanho** paravam o `extract`: patch 7.
4. **Vídeo em executável separado, interpretado, roda a 41 fps** com falhas no som; nativo, a 59.
5. **Teste de resistência às cegas pode acabar em replay ou menu.** Conferir as capturas; o `resistencia.py` volta à partida sozinho (sequência de menus deste jogo: adaptar).
6. **Widescreen sem mexer no descarte:** o jogo já desenhava além das bordas do 4:3. Testar isso ao vivo antes de procurar endereços.
7. **HUD por tabela exata de elementos.** A regra por posição na tela errou nos cronômetros do modo contra o relógio.
8. **A pausa voltava para 4:3 e cortava o HUD.** Não havia variável de pausa confiável; a função foi achada pelo texto da tela.
9. **O gancho da pausa derrubou os 5 módulos nativos a 0 despachos,** sem erro, até recompilar.
10. **O usuário quis o launcher antes do jogo,** com proporção e contador de quadros na aba Display: patches 8 e 9.

Método completo: `09-widescreen-e-menu.md`.