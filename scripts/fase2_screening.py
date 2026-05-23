"""
Fase 2 — Triagem de texto completo (baseada em abstract+keywords+venue).
Critérios aplicados com mais rigor que na Fase 1:
  I1: predição de viralidade/popularidade é a TAREFA PRINCIPAL
  I2: caráter precoce (early observation window, pre-publication, ou cascade inicial)
  I3: plataforma de rede social (Twitter, Weibo, Facebook, Reddit, TikTok, Instagram, YouTube, etc.)
  I4: avaliação empírica com dados reais e métricas quantitativas
  I5: artigo completo (não survey sem metodologia própria, não capítulo de livro)
Novos critérios de exclusão aplicados na Fase 2:
  E4b: predição MICROSCÓPICA de difusão (prediz qual usuário será infectado a seguir),
       não predição de TAMANHO/POPULARIDADE do cascade
  E8b: survey, revisão bibliométrica ou paper puramente teórico/simulação sem avaliação empírica própria
"""

import csv
from collections import Counter

PHASE2 = {
    # ── EXCLUÍDOS na Fase 2 ──────────────────────────────────────────────────
    # E4b — predição microscópica de difusão (quem será infectado), não virali‑dade
    "A014": ("Exclude", "E4b — DeepInf prediz influência social no nível de usuário (quem será influenciado), não viralidade de conteúdo"),
    "A020": ("Exclude", "E4b — ACET prevê 'future infected users' em difusão de informação (microscópico); métricas Map@k e Hits@k"),
    "A030": ("Exclude", "E4b — detecta se spreading de meme é sustentado por campanha promocional (detecção, não predição de viralidade)"),
    "A037": ("Exclude", "E4b — GRASS: predição microscópica de cascade (próximo usuário infectado); métricas hits@k e map@k"),
    "A045": ("Exclude", "E4b — prevê 'future infected users' durante difusão (microscópico); não prediz tamanho/popularidade do cascade"),
    "A047": ("Exclude", "E4b — prevê caminhos de propagação (forecasting of propagation paths); microscópico, não virali‑dade"),
    "A052": ("Exclude", "E4b — prevê próximo usuário no cascade (seq2seq next-user); métricas HITS e MAP"),
    "A076": ("Exclude", "E4b — RD-GCN prevê 'potential users that will be affected' (microscópico); métricas hits@k e map@k"),
    "A143": ("Exclude", "E4b — DeepCS: estimativa de susceptibilidade peer-to-peer (probabilidade de influência entre usuários), não viralidade"),
    "A208": ("Exclude", "E4b — DSHCL: predição de difusão de informação (usuários futuros afetados); dual-state user representations"),
    "A214": ("Exclude", "E4b — prevê quais usuários participarão da difusão a partir dos k primeiros adotantes (microscópico)"),
    "A246": ("Exclude", "E4b — prediz popularidade de CONTAS do Twitter (account-level), não viralidade de conteúdo"),
    "A252": ("Exclude", "E4b — DCE prevê infecção de nós e ordem de infecção (microscópico), não tamanho de cascade"),
    "A257": ("Exclude", "E4b — CPPNP: predição de influência social no nível de usuário (quem influencia quem)"),
    # E4 — tarefa errada (não virali‑dade de conteúdo em redes sociais)
    "A021": ("Exclude", "E4 — predição de sucesso de campanha Kickstarter (crowdfunding); plataforma não é rede social; viralidade mostrada como fator menor"),
    "A066": ("Exclude", "E4 — análise de causalidade Granger entre viralidade e sucesso musical em plataformas de streaming; sem modelo preditivo empírico de virali‑dade"),
    "A092": ("Exclude", "E8 — capítulo de livro sobre modelagem de difusão viral em redes sociais; sem metodologia de predição empírica original"),
    "A102": ("Exclude", "E4 — virali‑dade inter-media de estrelas de cinema (não conteúdo de rede social); predição de desempenho de filmes"),
    "A136": ("Exclude", "E4 — DHP: metodologia geral de predição de eventos em múltiplos domínios (epidemias, redes sociais, crimes); virali‑dade de conteúdo em redes sociais não é tarefa principal"),
    "A226": ("Exclude", "E8 — análise estrutural de 432 M cascades; previsão mencionada apenas como aplicação futura; sem metodologia de predição empírica"),
    "A254": ("Exclude", "E8 — seleção de keywords para topic modeling; predição de virali‑dade usada apenas como baseline de comparação"),
    # E8b — survey, paper teórico/simulação, sem metodologia de predição empírica própria
    "A012": ("Exclude", "E8b — modelagem teórica/simulação de processos de informação em redes com comportamento de grupo induzido; sem avaliação empírica de predição de virali‑dade"),
    "A132": ("Exclude", "E8b — survey de deep learning para predição de cascade de informação; sem metodologia original de predição"),
    "A162": ("Exclude", "E8b — estudo laboratorial com dados fisiológicos (GSR, expressão facial) para prever engajamento; não é predição de virali‑dade em redes sociais"),
    "A184": ("Exclude", "E8b — survey sobre predição de virali‑dade de smartphones via Twitter; sem metodologia original"),
    "A189": ("Exclude", "E8b — framework DSS para gestão de canais YouTube; predição de virali‑dade não é contribuição central"),
    "A196": ("Exclude", "E8b — caracterização descritiva de discussões de criptomoedas no Reddit; sem modelo de predição de virali‑dade"),
    "A198": ("Exclude", "E8b — survey de graph representation learning para predição de popularidade; sem metodologia original"),
    "A269": ("Exclude", "E8b — visão geral do uso de IA em redes sociais; sem metodologia específica de predição de virali‑dade"),
    "A273": ("Exclude", "E8b — ACM Computing Surveys: revisão de análise de cascade de informação; sem metodologia original"),
    "A288": ("Exclude", "E8b — modelo matemático PHSU de marketing em redes scale-free (simulação); sem avaliação empírica em plataforma de rede social"),

    # ── UNCERTAIN — não é possível confirmar critério-chave sem texto completo ─
    "A022": ("Uncertain", "I3 não confirmado: SED é metodologia geral de previsão de processo estocástico; verificar se aplica especificamente a cascade social media"),
    "A023": ("Uncertain", "I4/I2 parcialmente confirmados: modelo teórico de urna para distribuição de tamanho de cascade; verificar se há avaliação empírica predictiva"),
    "A026": ("Uncertain", "I3 não confirmado: MRS-RMTPP é framework geral (trens + redes sociais); verificar se dados de cascade em redes sociais são o foco principal"),
    "A034": ("Uncertain", "I1 parcial: análise de cascade com componente de time-series forecasting no Reddit; verificar se predição de popularidade/viralidade é resultado central"),
    "A055": ("Uncertain", "I3 a verificar: Tencent News é plataforma de agregação de notícias com features sociais; verificar se plataforma qualifica como rede social nos critérios"),
    "A059": ("Uncertain", "I3 parcial: Casformer avalia em datasets de rede social E de citação acadêmica; verificar qual é o foco principal e se I3 (rede social) é cumprido"),
    "A086": ("Uncertain", "I3 não confirmado: modelo de crescimento de popularidade de 'online content' em geral; verificar plataforma específica de rede social"),
    "A103": ("Uncertain", "I2/metodologia a verificar: previsão de virali‑dade de anúncios no Facebook usando fMRI; verificar se metodologia e dados estão dentro do escopo da RS"),
    "A158": ("Uncertain", "I3 a verificar: previsão de popularidade de tópicos virais em BBS chinês (maior BBS da China); verificar se plataforma qualifica como rede social"),
    "A183": ("Uncertain", "I2 a verificar: predição de views de anúncios YouTube com features simples (likes, dislikes, views); verificar se há componente de predição precoce"),
    "A193": ("Uncertain", "I3 não confirmado: DeepHA-ICPM avalia em HEP-PH, BlogCatalog, Flickr — plataformas não-sociais; verificar se rede social é incluída"),
    "A194": ("Uncertain", "I3 não confirmado: datasets não especificados no abstract; verificar se plataforma de rede social é usada"),
    "A200": ("Uncertain", "I3 a verificar: predição de popularidade no Tencent News; verificar se plataforma qualifica como rede social nos critérios"),
    "A217": ("Uncertain", "I3 a verificar: SFA-ICBDM usa dataset MemeTracker; verificar se plataforma qualifica como rede social"),
    "A218": ("Uncertain", "I3 a verificar: predição de cascade no Stack Exchange; verificar se plataforma Q&A qualifica como rede social nos critérios"),

    # ── INCLUDE — confirmados para síntese ───────────────────────────────────
    "A011": ("Include", "I1+I2+I3+I4: modelo competitivo de predição de popularidade em rede social usando matriz de correlação"),
    "A197": ("Include", "I1+I2+I3+I4: predição de popularidade de notícias online pré-publicação com metadata de conteúdo (shares, likes, comments)"),
    "A003": ("Include", "I1+I2+I3+I4: predição de timing de virali‑dade com 20% dos dados de cascade em Digg"),
    "A004": ("Include", "I1+I2+I3+I4: predição do processo de cascade a partir do estágio inicial em grande rede social"),
    "A005": ("Include", "I1+I2+I3+I4: predição do ciclo de vida de posts em Facebook dentro de 30 min"),
    "A006": ("Include", "I1+I2+I3+I4: PT-GCN para popularidade early-stage no Weibo/Twitter"),
    "A009": ("Include", "I1+I2+I3+I4: ConCat modela continuous-time cascade dynamics para predição de popularidade; menciona retweets de tweets"),
    "A010": ("Include", "I1+I2+I3+I4: predição de virali‑dade de tweets jornalísticos no Twitter com RoBERTa"),
    "A013": ("Include", "I1+I2+I3+I4: classificação de virali‑dade de tweets indonésios com IndoBERT e RoBERTa (Twitter X)"),
    "A015": ("Include", "I1+I2+I3+I4: predição multimodal de popularidade de tweets (retweet wars) no Twitter"),
    "A016": ("Include", "I1+I2+I3+I4: predição de outbreak de cascade usando subcascades como features em redes sociais"),
    "A018": ("Include", "I1+I2+I3+I4: ViralBERT-ID — predição de virali‑dade de tweets indonésios no Twitter/X"),
    "A019": ("Include", "I1+I2+I3+I4: predição de popularidade de longo prazo a partir de reposts iniciais no WeChat/Weibo"),
    "A025": ("Include", "I1+I2+I3+I4: predição de popularidade em horizontes arbitrários no Facebook com Hawkes process"),
    "A028": ("Include", "I1+I2+I3+I4: comparação sistemática de métodos de predição de cascade viral em redes sociais"),
    "A029": ("Include", "I1+I2+I3+I4: VGCas — distingue estrutura de cascade e global para predição de popularidade no Twitter e Weibo"),
    "A031": ("Include", "I1+I2+I3+I4: estudo empírico dos limites de predição de tamanho de cascade no Twitter"),
    "A032": ("Include", "I1+I2+I3+I4: CasWarn — predição de virali‑dade de cascade com fusão de features em redes sociais"),
    "A035": ("Include", "I1+I2+I3+I4: análise de padrões de estrutura e predição de crescimento de cascade em redes sociais"),
    "A036": ("Include", "I1+I2+I3+I4: PiGCN — predição de cascade com physics-informed GCN no Weibo"),
    "A040": ("Include", "I1+I2+I3+I4: TiSA — predição de popularidade de informação com self-attention em redes sociais"),
    "A042": ("Include", "I1+I2+I3+I4: caracterização e predição de virali‑dade de conteúdo de cibersegurança no Reddit"),
    "A044": ("Include", "I1+I2+I3+I4: ViralBERT — predição de virali‑dade de tweets no Twitter com BERT"),
    "A046": ("Include", "I1+I2+I3+I4: identificação precoce de tweets virais em incidentes comunitários no Twitter"),
    "A048": ("Include", "I1+I2+I3+I4: impacto de evento de crise (invasão Ucrânia) em modelos de predição de virali‑dade no Twitter"),
    "A049": ("Include", "I1+I2+I3+I4: comparação de algoritmos ML para predição de virali‑dade de tweets no Twitter"),
    "A051": ("Include", "I1+I2+I3+I4: RABDGA — predição de popularidade de micro-vídeos em redes sociais com retrieval multimodal"),
    "A054": ("Include", "I1+I2+I3+I4: detecção precoce de buzzes virais de curta duração no Facebook"),
    "A058": ("Include", "I1+I2+I3+I4: CasDO — predição de popularidade de cascade com diffusion probabilístico e neural ODEs"),
    "A061": ("Include", "I1+I2+I3+I4: predição precoce de virali‑dade de cascade (order-of-magnitude) em redes sociais"),
    "A062": ("Include", "I1+I2+I3+I4: HIP — predição de popularidade de vídeos YouTube usando promoções no Twitter (Hawkes)"),
    "A063": ("Include", "I1+I2+I3+I4: ExCas — predição de popularidade de cascade com interpretabilidade (information bottleneck)"),
    "A067": ("Include", "I1+I2+I3+I4: predição de tempo de burst a partir de dados iniciais de cascade em microblog"),
    "A070": ("Include", "I1+I2+I3+I4: influência emocional de propagadores em predição de repostagem em redes sociais"),
    "A072": ("Include", "I1+I2+I3+I4: influência de usuários influentes na predição de popularidade de tweets de notícias no Twitter"),
    "A073": ("Include", "I1+I2+I3+I4: TSGNN — predição de tamanho de cascade com GNN + semântica textual em redes sociais"),
    "A074": ("Include", "I1+I2+I3+I4: CAS2VEC — predição de virali‑dade de cascade agnóstico à rede em redes sociais"),
    "A078": ("Include", "I1+I2+I3+I4: predição de virali‑dade de clipes de dança no TikTok (framework multimodal)"),
    "A079": ("Include", "I1+I2+I3+I4: AMCFG — predição de popularidade de vídeos online com robustez temporal (test-time adaptation)"),
    "A081": ("Include", "I1+I2+I3+I4: MDDAN/AMDDAN — predição de influência de cascade a partir de séries temporais de cascade"),
    "A082": ("Include", "I1+I2+I3+I4: BuzzProphet — predição de popularidade de hashtag com raciocínio LLM em redes sociais"),
    "A083": ("Include", "I1+I2+I3+I4: predição de virali‑dade de imagens no Reddit com visão computacional"),
    "A085": ("Include", "I1+I2+I3+I4: CollaborateCas — predição de popularidade de cascade com graph attention colaborativo"),
    "A087": ("Include", "I1+I2+I3+I4: predição de popularidade para YouTube/notícias com Hawkes+RNN (múltiplas fontes externas)"),
    "A088": ("Include", "I1+I2+I3+I4: predição de popularidade de eventos sociais em plataformas de redes sociais"),
    "A089": ("Include", "I1+I2+I3+I4: seleção de features para predição de crescimento de cascade no Twitter"),
    "A097": ("Include", "I1+I2+I3+I4: predição de virali‑dade de tweets no Twitter com CNN+BERT"),
    "A098": ("Include", "I1+I2+I3+I4: predição de incremento de cascade com attention neural no Twitter e AMiner"),
    "A100": ("Include", "I1+I2+I3+I4: fusão vision-language para predição de popularidade de vídeos em redes sociais (SMP 2025)"),
    "A104": ("Include", "I1+I2+I3+I4: CasTCN — predição de cascade com temporal convolutional networks no Weibo"),
    "A105": ("Include", "I1+I2+I3+I4: WeSeer — análise visual para predição de popularidade de artigos WeChat"),
    "A106": ("Include", "I1+I2+I3+I4: SOM para predição de tendências de disseminação de vídeos de turismo no YouTube Shorts"),
    "A108": ("Include", "I1+I2+I3+I4: Evons dataset — predição de virali‑dade de notícias (falsas+reais) no Facebook"),
    "A110": ("Include", "I1+I2+I3+I4: predição de virali‑dade para posts de marketing em OSN chinesa (otome games)"),
    "A112": ("Include", "I1+I2+I3+I4: cascade modeling com multihead self-attention; foco em predição de longo prazo de cascade"),
    "A113": ("Include", "I1+I2+I3+I4: modelo mecanístico de spreading viral + predição de popularidade de tweets no Twitter"),
    "A116": ("Include", "I1+I2+I3+I4: GammaCas — predição de tamanho de cascade a partir de dados iniciais no Twitter"),
    "A117": ("Include", "I1+I2+I3+I4: Cas3D — predição de tamanho de cascade via distribuição de profundidade de difusão"),
    "A118": ("Include", "I1+I2+I3+I4: predição de nível de popularidade de hashtags no Twitter com propriedades de adoção inicial"),
    "A120": ("Include", "I1+I2+I3+I4: predição de virali‑dade de memes no Reddit (multimodal, análise de 16.968 memes)"),
    "A121": ("Include", "I1+I2+I3+I4: predição de popularidade de memes no Reddit com features de topicalidade"),
    "A123": ("Include", "I1+I2+I3+I4: predição de cascade de informação no Twitter com random walk e similaridade de usuários"),
    "A124": ("Include", "I1+I2+I3+I4: sinal composto de engajamento para predição precoce de virali‑dade no Twitter"),
    "A125": ("Include", "I1+I2+I3+I4: exploração dos limites de predição de cascade de informação no Twitter"),
    "A126": ("Include", "I1+I2+I3+I4: MSRL — serviço de predição de popularidade online via reinforcement learning em redes sociais"),
    "A128": ("Include", "I1+I2+I3+I4: predição de difusão em cascade em Sina Weibo com features multidimensionais"),
    "A129": ("Include", "I1+I2+I3+I4: predição precoce de virali‑dade de hashtag com condutância no Twitter"),
    "A130": ("Include", "I1+I2+I3+I4: LSTM para predição de outbreak de cascade precoce no Twitter e Weibo"),
    "A131": ("Include", "I1+I2+I3+I4: FedDGL — predição de popularidade de cascade com dynamic graph learning em redes sociais"),
    "A133": ("Include", "I1+I2+I3+I4: TCAN — predição de popularidade de cascade com time embedding no Weibo"),
    "A134": ("Include", "I1+I2+I3+I4: ML para predição de popularidade de tweets com imagens no Twitter"),
    "A135": ("Include", "I1+I2+I3+I4: predição de breakout de hashtag no Twitter com sliding window e random forest"),
    "A137": ("Include", "I1+I2+I3+I4: modelo matemático de difusão para predição de popularidade de vídeos YouTube"),
    "A139": ("Include", "I1+I2+I3+I4: DeepHawkes — predição de popularidade a partir do histórico de cascade no Weibo"),
    "A140": ("Include", "I1+I2+I3+I4: predição de popularidade de conteúdo com influência social e homofilia em redes sociais"),
    "A142": ("Include", "I1+I2+I3+I4: predição de virali‑dade de memes no Reddit com ML baseado em conteúdo"),
    "A144": ("Include", "I1+I2+I3+I4: HIPie + Hawkes — identificação e predição de virali‑dade de vídeos YouTube"),
    "A145": ("Include", "I1+I2+I3+I4: janela de observação adaptativa para predição de popularidade no Twitter"),
    "A146": ("Include", "I1+I2+I3+I4: predição de adoção de meme (hashtags/URLs) com alinhamento tópico no Twitter"),
    "A148": ("Include", "I1+I2+I3+I4: GTHNN — multitask (difusão + popularidade) com hypergraph neural network"),
    "A149": ("Include", "I1+I2+I3+I4: CasHAN — predição de incremento de cascade com atenção hierárquica"),
    "A150": ("Include", "I1+I2+I3+I4: predição de virali‑dade de imagens com pairwise neural network"),
    "A151": ("Include", "I1+I2+I3+I4: CasDENN — predição de popularidade de cascade via degree distribution no Weibo"),
    "A152": ("Include", "I1+I2+I3+I4: Hawkes process para predição de popularidade no Twitter (bridge feature-driven + generativo)"),
    "A155": ("Include", "I1+I2+I3+I4: classificação de virali‑dade de tweets indonésios com XGBoost+IndoBERT"),
    "A157": ("Include", "I1+I2+I3+I4: predição de estrutura e crescimento de árvore de conversa no Reddit e Twitter"),
    "A159": ("Include", "I1+I2+I3+I4: CasFlow — predição de tamanho de cascade a partir de 30 min de observação"),
    "A161": ("Include", "I1+I2+I3+I4: predição de virali‑dade de tweets com algoritmos ML no Twitter"),
    "A163": ("Include", "I1+I2+I3+I4: METAS — predição de cascade de tweets de marcas no Twitter com Hawkes multivariado"),
    "A164": ("Include", "I1+I2+I3+I4: MemeSequencer — embedding de memes + predição de virali‑dade como tarefa demonstrada"),
    "A166": ("Include", "I1+I2+I3+I4: predição de popularidade de eventos em redes sociais com DNN e atenção (early stage)"),
    "A167": ("Include", "I1+I2+I3+I4: predição de virali‑dade de tópicos de notícias em redes sociais com dados do Twitter"),
    "A170": ("Include", "I1+I2+I3+I4: predição de processo de cascade a partir do estágio inicial com survival model"),
    "A171": ("Include", "I1+I2+I3+I4: ViralGCN — predição precoce de popularidade viral de conteúdo no Weibo"),
    "A172": ("Include", "I1+I2+I3+I4: sistema de detecção de buzz (BDS) para posts virais no Facebook (>97% recall)"),
    "A173": ("Include", "I1+I2+I3+I4: estudo comparativo de abordagens transacionais vs semânticas para predição de cascade no Twitter"),
    "A174": ("Include", "I1+I2+I3+I4: predição da propagação de novo tweet no Twitter com LDA + estrutura de rede"),
    "A175": ("Include", "I1+I2+I3+I4: predição de popularidade de conteúdo com weak tie theory no Facebook"),
    "A176": ("Include", "I1+I2+I3+I4: predição de cascade com Hawkes process e influência local de usuários em redes sociais"),
    "A177": ("Include", "I1+I2+I3+I4: seleção de features com metaheurística para predição de retweet em eleições indinas no Twitter"),
    "A178": ("Include", "I1+I2+I3+I4: predição de retweet de tweets tailandeses no Twitter com decision tree"),
    "A185": ("Include", "I1+I2+I3+I4: predição da influência de mensagem viral em campanha de VM no Weibo (FEM model)"),
    "A187": ("Include", "I1+I2+I3+I4: Reddit-V dataset + avaliação LLM zero-shot para predição de virali‑dade no Reddit"),
    "A188": ("Include", "I1+I2+I3+I4: CRPP — predição de virali‑dade competitiva de hashtags no Twitter (Hawkes competing)"),
    "A190": ("Include", "I1+I2+I3+I4: predição robusta de virali‑dade de notícias via pipeline fault-tolerant (Facebook/GooglePlus/LinkedIn)"),
    "A191": ("Include", "I1+I2+I3+I4: CasTformer — Transformer para predição de tamanho de cascade em redes sociais"),
    "A202": ("Include", "I1+I2+I3+I4: RNN-HMFC — predição precoce de outbreak de cascade no Twitter com LSTM+GRU"),
    "A203": ("Include", "I1+I2+I3+I4: NPP — deep learning para predição de popularidade de conteúdo em redes sociais"),
    "A204": ("Include", "I1+I2+I3+I4: social sensors para detecção precoce de outbreaks virais no Twitter/Facebook/Reddit"),
    "A205": ("Include", "I1+I2+I3+I4: CaSTGCN — predição de tamanho incremental de cascade com GCN espaço-temporal"),
    "A209": ("Include", "I1+I2+I3+I4: CTformer — predição de tamanho de cascade via diversidade de relacionamentos"),
    "A210": ("Include", "I1+I2+I3+I4: DeepCas — predição end-to-end de tamanho de cascade a partir de cascade inicial"),
    "A211": ("Include", "I1+I2+I3+I4: predição de popularidade de conteúdo online com cascade graph e temporal features"),
    "A212": ("Include", "I1+I2+I3+I4: medição e detecção de virali‑dade no Twitter (Viral Tweets topic); detecção precoce com F1=0.79"),
    "A219": ("Include", "I1+I2+I3+I4: fusão de modelos complementares para predição de popularidade no Twitter e Flickr"),
    "A220": ("Include", "I1+I2+I3+I4: medidas de entropia para quantificar previsibilidade de cascade volumes no Twitter"),
    "A222": ("Include", "I1+I2+I3+I4: SRACas — cascade popularity prediction com social role-aware graph neural network"),
    "A223": ("Include", "I1+I2+I3+I4: predição de virali‑dade de gráficos/infográficos no Twitter"),
    "A224": ("Include", "I1+I2+I3+I4: TCSE-Net — predição de popularidade de conteúdo online a partir de cascade observado"),
    "A225": ("Include", "I1+I2+I3+I4: CasTemporalGCN — predição explicitamente precoce de crescimento de cascade no Weibo"),
    "A227": ("Include", "I1+I2+I3+I4: predição de virali‑dade e popularidade de vídeos YouTube via dados do Twitter"),
    "A229": ("Include", "I1+I2+I3+I4: PoPreRo — dataset e modelos para predição de popularidade de posts romenos no Reddit"),
    "A233": ("Include", "I1+I2+I3+I4: predição de cascade de fotos no Flickr com decomposição espaço-temporal"),
    "A234": ("Include", "I1+I2+I3+I4: predição de estrutura de cascade e recorrência de outbreaks em microblogs"),
    "A236": ("Include", "I1+I2+I3+I4: predição de timing de virali‑dade no Twitter e Digg a partir de dados parciais de cascade"),
    "A239": ("Include", "I1+I2+I3+I4: detecção precoce de potencial viral em OSN com análise de contágio local/global"),
    "A240": ("Include", "I1+I2+I3+I4: predição de virali‑dade de click-bait no Twitter (17.745 tweets)"),
    "A241": ("Include", "I1+I2+I3+I4: SkipCas — predição de crescimento de cascade com skip-gram no Twitter/Weibo"),
    "A243": ("Include", "I1+I2+I3+I4: CasGAT — predição de cascade com graph attention (end-to-end deep learning)"),
    "A244": ("Include", "I1+I2+I3+I4: previsão de ciclo de vida de cascade (surge/declínio) no Weibo via Granger causality + VAR"),
    "A247": ("Include", "I1+I2+I3+I4: SEISMIC — predição de popularidade de tweets após 1h de observação (15% erro)"),
    "A249": ("Include", "I1+I2+I3+I4: VIP — predição de propagação de URLs no Twitter com modelo de viés cognitivo"),
    "A253": ("Include", "I1+I2+I3+I4: aprendizado de features para predição de popularidade no Twitter/Instagram"),
    "A255": ("Include", "I1+I2+I3+I4: ranking de virali‑dade no Twitter com gradient boosting, 18 idiomas, explainability"),
    "A256": ("Include", "I1+I2+I3+I4: unified diffusion model com multi-task learning — inclui predição macro de popularidade"),
    "A259": ("Include", "I1+I2+I3+I4: dual mixture Hawkes para predição de popularidade de itens online (YouTube vídeos + notícias)"),
    "A261": ("Include", "I1+I2+I3+I4: CST-Net — predição de popularidade de cascade com comunidades em dataset de microblog"),
    "A264": ("Include", "I1+I2+I3+I4: predição de engajamento de usuários em cascades para períodos de observação arbitrários"),
    "A265": ("Include", "I1+I2+I3+I4: mining de preditores chave para outbreak de eventos em redes sociais"),
    "A266": ("Include", "I1+I2+I3+I4: predição de popularidade de vídeos YouTube na comunidade Sinhala com ML"),
    "A268": ("Include", "I1+I2+I3+I4: predição de virali‑dade de memes no Twitter com ML"),
    "A271": ("Include", "I1+I2+I3+I4: predição de virali‑dade de tweets com RNN-LSTM no Twitter (F1=0.845)"),
    "A274": ("Include", "I1+I2+I3+I4: estudo de predição de cascade curto vs longo prazo no Weibo (análise de features)"),
    "A277": ("Include", "I1+I2+I3+I4: predição precoce da VIRALI‑DADE de fake news usando ML e análise textual"),
    "A278": ("Include", "I1+I2+I3+I4: CasSeqGCN — predição de tamanho de cascade com estrutura + temporal features"),
    "A280": ("Include", "I1+I2+I3+I4: predição de popularidade de vídeos antes da publicação com Grad-CAM e atenção"),
    "A281": ("Include", "I1+I2+I3+I4: predição de flash crowd e trending viral no Twitter com features de sentimento"),
    "A282": ("Include", "I1+I2+I3+I4: predição precoce de contagem de retweets durante eleições no Twitter (primeiros minutos)"),
    "A283": ("Include", "I1+I2+I3+I4: predição de virali‑dade com graphlet features locais em redes sociais"),
    "A284": ("Include", "I1+I2+I3+I4: predição de popularidade de tweets no Twitter com random forest e SHAP"),
    "A286": ("Include", "I1+I2+I3+I4: predição de virali‑dade de notícias em redes sociais com SVM, RF e KNN"),
}

CSV_PATH = "screening_phase1.csv"

# Load CSV and add Phase2 columns
with open(CSV_PATH, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
    fieldnames = list(rows[0].keys())

# Add Phase2 columns if not present
if "Phase2_Decision" not in fieldnames:
    fieldnames += ["Phase2_Decision", "Phase2_Reason"]

# Only process Phase 2 eligible articles
phase2_ids = {r["ID"] for r in rows if r["Final_Decision"] in ("Include", "Uncertain")}
missing = phase2_ids - set(PHASE2.keys())
extra = set(PHASE2.keys()) - phase2_ids

updated = 0
for row in rows:
    art_id = row["ID"]
    if art_id in PHASE2:
        row["Phase2_Decision"] = PHASE2[art_id][0]
        row["Phase2_Reason"] = PHASE2[art_id][1]
        updated += 1
    else:
        row.setdefault("Phase2_Decision", "")
        row.setdefault("Phase2_Reason", "")

with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

counts = Counter(r["Phase2_Decision"] for r in rows if r["Phase2_Decision"])
print("Fase 2 — Phase2_Decision:")
for k, v in sorted(counts.items()):
    print(f"  {k}: {v}")
print(f"\nTotal processado: {updated}/197")

if missing:
    print(f"\nArtigos Phase2 sem decisão: {sorted(missing)}")
if extra:
    print(f"IDs em PHASE2 não encontrados no CSV: {sorted(extra)}")
