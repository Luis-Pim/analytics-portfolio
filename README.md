# Analytics Portfolio | Luis Pim

Portfólio independente de análise de dados e modelagem aplicada a negócios.

[Visualizar portfólio](https://luis-pim.github.io/analytics-portfolio/)

## Projetos

- Risco e carteira de crédito: HMEQ
- Desempenho comercial: Superstore Sales Forecasting
- Segmentação: Mall Customers, K-means e Silhouette
- Retenção: IBM Telco Customer Churn (análise descritiva)
- Rentabilidade: Sample Superstore
- Validação de modelos: regressão logística e Random Forest, HMEQ

## Reprodução

```bash
pip install -r requirements.txt
python train.py
python build_reports.py
python -m http.server 8000
```

Os relatórios HTML consomem JSON gerado pelos scripts. Também é possível executar o workflow manualmente no GitHub Actions. Plotly é carregado por CDN.

## Limitações

HMEQ não contém datas adequadas a um backtest temporal; a validação é feita em holdout estratificado e por decis de risco. As variáveis precisam de auditoria de disponibilidade no momento da decisão de crédito. Os relatórios comerciais, de carteira e churn são exploratórios, não modelos preditivos. As bases de varejo e telecomunicações não representam dados bancários. Nenhum dado interno de instituição financeira é utilizado.
