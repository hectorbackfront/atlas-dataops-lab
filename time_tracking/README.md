# Sistema de Registro de Ponto

Este módulo cria um sistema simples de registro de ponto que calcula, a partir do salário mensal, o total a receber, minutos faltantes (com desconto) e minutos extras (com pagamento de hora extra).

## O que o cálculo considera

- **Minutos esperados**: soma do tempo previsto para cada dia (ou um valor mensal fixo, se informado).
- **Minutos trabalhados**: soma de todos os intervalos registrados.
- **Minutos faltantes**: diferença negativa entre trabalhado e esperado.
- **Minutos extras**: diferença positiva entre trabalhado e esperado.
- **Valor por minuto**: salário mensal dividido pelos minutos esperados do mês.
- **Desconto**: minutos faltantes x valor por minuto.
- **Hora extra**: minutos extras x valor por minuto x multiplicador de hora extra.

## Como usar

1. Crie um arquivo JSON de entrada (exemplo abaixo).
2. Rode o script:

```bash
python time_tracking/ponto.py caminho/para/entrada.json
```

### Exemplo de JSON

```json
{
  "monthly_salary": 3000.0,
  "overtime_multiplier": 1.5,
  "monthly_expected_minutes": 9600,
  "records": [
    {
      "date": "2024-09-02",
      "expected_minutes": 480,
      "sessions": [
        {"start": "09:00", "end": "12:00"},
        {"start": "13:00", "end": "18:00"}
      ]
    },
    {
      "date": "2024-09-03",
      "expected_minutes": 480,
      "sessions": [
        {"start": "09:15", "end": "12:00"},
        {"start": "13:00", "end": "18:30"}
      ]
    }
  ]
}
```

### Explicação dos campos

- `monthly_salary`: salário mensal da pessoa.
- `overtime_multiplier`: multiplicador de hora extra (ex: 1.5 para 50% adicional).
- `monthly_expected_minutes`: minutos esperados do mês (opcional). Se não informar, o sistema usa a soma dos `expected_minutes` de cada registro.
- `records`: lista de dias trabalhados.
  - `date`: data do registro.
  - `expected_minutes`: minutos esperados naquele dia.
  - `sessions`: lista de intervalos de trabalho com `start` e `end` em `HH:MM`.

## Saída

O script imprime um resumo com minutos esperados, trabalhados, faltantes, extras e valores financeiros calculados.
