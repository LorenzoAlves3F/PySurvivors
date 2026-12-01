# PySurvivors

Jogo 2D de sobrevivência desenvolvido para o T2 por Lorenzo e Carlos, com Python e pygame-ce.

## Executar

Requer Python 3.13 ou 3.14. No Windows:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

Depois da instalação também é possível abrir `jogar.bat`. No Linux/macOS, use `.venv/bin/python`.

## Como jogar

- WASD: mover; armas atacam automaticamente.
- Setas e Enter ou clique: navegar nos menus.
- Esquerda/direita na opção Dificuldade: alternar Fácil, Médio e Difícil.
- 1–3 ou clique: escolher melhorias; R permite rerrolar quando houver tentativas.
- ESC: pausar/retomar; M na pausa abandona sem recompensa.
- Game Over: digitar nome e salvar com Enter; depois R reinicia e M volta ao menu.
- F2: ligar/desligar áudio.

No Bosque, sobreviva às hordas por dois minutos. Nas Ruínas, desvie das áreas marcadas antes da explosão das runas. A sobrevivência continua indefinidamente. A dificuldade altera velocidade, vida e frequência dos inimigos.

A pontuação é o tempo sobrevivido, com desempate por abates. O ranking, as moedas, a loja e os desbloqueios ficam em `pysurvivors.db`, criado ao lado de `main.py`. Resultados são salvos no Game Over. Fechar uma partida em andamento não permite retomá-la. Erros e acontecimentos são registrados em `error.log`.

## Verificar

```powershell
python -m unittest discover -s tests -v
python -m tests.simular
```

Os testes usam bancos temporários. A simulação usa invencibilidade para verificar estabilidade.

## Créditos dos personagens

- Mago: *Hexen: Beyond Heretic*, Raven Software. Folha [Mage](https://www.spriters-resource.com/ms_dos/hexenbeyondheretic/asset/30628/), contribuição PGE; apenas Blue/Walking.
- Caçador: fan-art baseada em *Metroid*, Nintendo. Folha [GF Trooper](https://www.spriters-resource.com/custom_edited/metroidcustoms/asset/85304/), assinatura Physix, upload Hydorah.
- Guardião: *Undertale*, Toby Fox. Folha [Royal Guards 01 & 02](https://www.spriters-resource.com/pc_computer/undertale/asset/79419/), upload Insert Kert e contribuição asym; usado RG01.

As folhas foram fornecidas por Lorenzo. Os créditos identificam as fontes; não atribuem licença livre às artes de terceiros.
