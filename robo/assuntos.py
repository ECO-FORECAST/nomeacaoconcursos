"""Separa cada questão por assunto dentro da disciplina, pelos termos próprios de cada assunto. Classificação feita pelo Nomeação.
Cada linha: assunto: termos (sem acento, minúsculas, regex; valem do começo da palavra). Sem termo próprio, a questão fica sem assunto."""
import re,unicodedata
T={
'Direito Constitucional':r'''
Teoria da Constituição: constitucionalismo|neoconstitucional|classificac\w+ das constituicoes|constituicao (?:rigida|flexivel|sintetica|analitica|dogmatica|promulgada|outorgada|dirigente|garantia|semirrigida)|sentido (?:sociologico|politico|juridico) de constituicao|lassalle|carl schmitt|kelsen|forca normativa da constituicao|elementos (?:limitativos|socioideologicos|organicos)|historia constitucional|constituicao de 19(?:34|37|46|67)|constituicao de 18(?:24|91)
Poder constituinte: poder constituinte|constituinte (?:originario|derivado|decorrente|reformador)|reforma constitucional|emenda(?:s)? constituciona\w+ .{0,60}(?:limit|clausula)|clausulas? petreas?|mutacao constitucional|recepcao|desconstitucionalizacao|repristinacao
Eficácia e aplicabilidade das normas: eficacia (?:plena|contida|limitada)|aplicabilidade (?:imediata|direta|mediata)|normas? programatica|norma constitucional de eficacia
Hermenêutica constitucional: hermeneutica|interpretacao (?:constitucional|conforme)|unidade da constituicao|concordancia pratica|maxima efetividade|metodo (?:topico|hermeneutico|normativo.estruturante|cientifico.espiritual)|peter haberle
Princípios fundamentais: principios fundamentais|fundamentos? da republica|objetivos? fundamenta\w+ da republica|pluralismo politico|valores sociais do trabalho|dignidade da pessoa humana|separacao (?:de|dos) poderes|relacoes internacionais|forma de governo|forma republicana
Direitos e deveres individuais e coletivos: direitos? (?:e garantias )?(?:fundamenta\w+|individua\w+)|art\. 5|liberdade de (?:expressao|crenca|reuniao|associacao|imprensa|locomocao|pensamento)|inviolabilidade|sigilo (?:bancario|das comunicacoes|telefonico)|domicilio|direito de (?:resposta|reuniao|peticao)|presuncao de inocencia|devido processo legal|juiz natural|irretroatividade|direito adquirido|associacoes|liberdade religiosa|reserva legal|razoavel duracao|extradi|igualdade
Remédios constitucionais: habeas (?:corpus|data)|mandado de (?:seguranca|injuncao)|acao popular|remedios? constitucion
Direitos sociais: direitos? socia\w+|liberdade sindical|sindicat\w+|direito de greve|trabalhadores urbanos e rurais|minimo existencial|reserva do possivel
Nacionalidade: nacionalidade|brasileiros? nat\w+|naturaliza\w+|apatrid|estrangeiros? resident
Direitos políticos e partidos: direitos? politic\w+|partidos? politic\w+|inelegibilidade|elegibilidade|sufragio|plebiscito|referendo|iniciativa popular|alistamento|filiacao partidaria|clausula de barreira
Organização do Estado e competências: organizacao (?:do estado|politico.administrativa)|federa(?:cao|lismo|tivo)|entes? federa\w+|competencia (?:privativa|exclusiva|comum|concorrente|suplementar|residual|legislativa|material)|legislar (?:sobre|concorrente|privativa)|autonomia (?:dos estados|dos municipios|municipal)|lei organica|constituicao estadual|territorios? federa|regioes metropolitanas|bens da uniao|criacao de municipios|municipios
Intervenção federal e estadual: intervencao (?:federal|estadual|do estado|nos municipios)|principios constitucionais sensiveis|representacao interventiva
Administração pública e servidores: administracao publica|servidor\w* public\w+|concurso publico|acumulacao (?:de|remunerada)|teto (?:constitucional|remuneratorio)|art\. 37|improbidade|estabilidade|aposentadoria|cargo em comissao|funcao de confianca|vinculacao ou equiparacao
Poder Legislativo: poder legislativo|congresso nacional|senado|camara dos deputados|deputad\w+|senador\w*|imunidade (?:parlamentar|formal|material)|comiss\w+ parlamentar\w* de inquerito|\bcpis?\b|parlamentar\w*|legislatura|sessao legislativa
Processo legislativo: processo legislativo|medidas? provisoria|lei (?:complementar|delegada)|iniciativa (?:privativa|reservada|de lei)|veto|sancao|projeto de lei|decretos? legislativ|emenda parlamentar|vicio (?:de iniciativa|formal)|quorum
Fiscalização e tribunais de contas: tribuna\w+ de contas|\btcu\b|controle externo|fiscalizacao (?:contabil|financeira)|ministerio publico de contas
Poder Executivo: poder executivo|presidente da republica|vice.presidente|crimes? de responsabilidade|ministros? de estado|governador\w*|prefeito\w*|impeachment|decreto autonomo|conselho da republica|conselho de defesa
Poder Judiciário: poder judiciario|supremo tribunal federal|superior tribunal de justica|conselho nacional de justica|\bcnj\b|magistrad\w+|juizes?|quinto constitucional|precatorio\w*|sumula vinculante|recurso extraordinario|justica (?:federal|estadual|do trabalho|militar|eleitoral)|tribuna\w+ (?:regiona\w+|superior\w*|de justica)|foro por prerrogativa|vitaliciedade
Funções essenciais à Justiça: ministerio publico|promotor\w*|procurador\w*|advocacia (?:publica|geral)|defensoria publica|defensor\w* public\w+|\bcnmp\b|funcoes essenciais|inamovibilidade
Controle de constitucionalidade: controle (?:de constitucionalidade|difuso|concentrado|abstrato|incidental|preventivo|repressivo)|(?:in)?constitucionalidade|acao (?:direta|declaratoria)|\badi\b|\badc\b|\badpf\b|\bado\b|descumprimento de preceito|modulacao|amicus curiae|erga omnes|efeito vinculante|reserva de plenario|pertinencia tematica
Defesa do Estado e segurança pública: estado de (?:defesa|sitio)|forcas armadas|seguranca publica|policia (?:federal|civil|militar|rodoviaria|penal|judiciaria)|guardas? municipa\w+|corpos? de bombeiros|art\. 144
Tributação e orçamento: sistema tributario|imunidade tributaria|orcament\w+|limitacoes? (?:ao|do) poder de tributar|financas publicas|lei de diretrizes|plano plurianual
Ordem econômica e financeira: ordem economica|atividade economica|livre (?:iniciativa|concorrencia)|politica (?:urbana|agricola|agraria|fundiaria)|reforma agraria|desapropriac|usucapiao|sistema financeiro nacional|monopolio|funcao social da propriedade
Ordem social: ordem social|seguridade social|assistencia social|previdencia|\bsus\b|saude|educacao|ensino|cultura|desporto|comunicacao social|meio ambiente|familia|crianca|adolescente|idos[oa]s?|indios?|indigena\w*|quilombola|ciencia e tecnologia
''',
'Direito Administrativo':r'''
Princípios e regime jurídico: principios? (?:da|do|que reg\w+ a|administrativ\w+|constituciona\w+|implicit\w+|explicit\w+)|regime juridico.administrativo|supremacia do interesse|indisponibilidade do interesse|moralidade|impessoalidade|publicidade|autotutela|seguranca juridica|razoabilidade|proporcionalidade|legalidade|eficiencia
Organização administrativa: administracao (?:direta|indireta)|autarqui\w+|fundac\w+ public\w+|empresas? (?:publica|estata)\w*|sociedades? de economia mista|desconcentra\w+|descentraliza\w+|agencias? (?:reguladora|executiva)\w*|consorcios? public\w+|orgaos? public\w+|teoria do orgao|avocacao|delegacao de competencia|conselhos? (?:profissiona|de fiscalizacao)
Terceiro setor: terceiro setor|organizac\w+ socia\w+|\boscip\b|\boscs?\b|organizac\w+ da sociedade civil|servicos? sociais? autonomo\w*|entidades? (?:paraestata|de apoio)|chamamento publico|termo de (?:fomento|colaboracao|parceria)|13\.019|sistema s\b
Poderes administrativos: poder\w* (?:de policia|disciplinar|hierarquic\w+|regulamentar|vinculad\w+|discricionari\w+|normativo|administrativ\w+)|abuso de poder|excesso de poder|desvio de (?:poder|finalidade)|autoexecutoriedade|coercibilidade
Atos administrativos: atos? administrativ\w+|atributos? do ato|elementos? do ato|requisitos? do ato|presuncao de legitimidade|motivac\w+|motivos? determinantes|anulacao|revogacao|convalidac\w+|licenca|permissao de uso|autorizacao|ato (?:vinculado|discricionario|composto|complexo|enunciativo)|merito administrativo|tredestinacao|cassacao|caducidade do ato
Licitações: licita\w+|pregao|pregoeir\w+|concorrencia|tomada de precos|leilao|dispensa de|inexig\w+|dialogo competitivo|registro de precos|14\.133|8\.666|10\.520|\brdc\b|habilitac\w+|adjudica\w+|homologa\w+|julgamento das propostas|menor preco|agente de contratacao|termo de referencia|estudo tecnico preliminar|contratacao direta|edital
Contratos administrativos: contratos? administrativ\w+|contratos? (?:de obra|firmado|celebrado)|clausulas? exorbitant\w+|equilibrio economico|reajust\w+|repactuac\w+|fato do principe|teoria da imprevisao|rescisao|extincao do contrato|aditiv\w+|garantia contratual|fiscal do contrato|gestor do contrato|garantia de execucao|contratad[oa]|matriz de riscos?|sancoes administrativas .{0,40}contrat
Convênios e parcerias: convenios?|contratos? de (?:gestao|repasse|programa|rateio)|6\.170|11\.531|termo de execucao descentralizada
Serviços públicos: servicos? public\w+|concess\w+|permissionari\w+|parcerias? publico.privad\w+|\bppps?\b|8\.987|11\.079|encampacao|caducidade|reversao dos bens|modicidade|tarifa\w*|usuari\w+ (?:do|de) servico|poder concedente|13\.460
Agentes públicos: agentes? public\w+|servidor\w*|cargos? public\w+|concurso publico|estabilidade|estagio probatorio|empregad\w+ public\w+|cargo em comissao|funcoes? de confianca|acumulac\w+|remunerac\w+|vacancia|posse|nomeac\w+|reintegrac\w+|reconduc\w+|readaptac\w+|reversao|remocao|redistribuic\w+|exercicio
Lei 8.112 e estatutos dos servidores: 8\.112|regime juridico (?:unico|dos servidores)|estatuto dos? (?:servidor|funcionari|policia|militar)\w*|lei complementar (?:estadual|distrital|municipal)|licenca (?:para|por|premio|capacitacao)|ferias|gratificac\w+|adicional\w*|indenizac\w+ ao servidor|ajuda de custo|diarias
Processo administrativo disciplinar: processo administrativo disciplinar|\bpad\b|sindicancia|demissao|penalidade\w* disciplinar\w*|infrac\w+ disciplinar\w*|regime disciplinar|advertencia|suspensao|inassiduidade|abandono de cargo|comissao processante
Processo administrativo: processos? administrativ\w+ (?!disciplinar)|9\.784|recurso administrativo|decadencia administrativa|prazo decadencial|competencia .{0,20}(?:irrenunciavel|delega)|administrad\w+ interessad\w+|instrucao do processo
Improbidade administrativa: improbidade|improb\w+|8\.429|14\.230|enriquecimento ilicito|lesao ao erario|dano ao erario
Responsabilidade civil do Estado: responsabilidade (?:civil|objetiva|subjetiva|extracontratual)|risco (?:administrativo|integral)|nexo (?:causal|de causalidade)|acao regressiva|direito de regresso|culpa (?:administrativa|exclusiva|concorrente|anonima)|falta do servico|indenizar|art\. 37, . 6
Controle da administração pública: controle (?:da administracao|administrativo|interno|externo|judicial|legislativo|jurisdicional)|tribuna\w+ de contas|mandado de seguranca|acao popular|acao civil publica|tomada de contas|coisa julgada administrativa|reclamacao administrativa
Bens públicos: bens? (?:public\w+|de uso|dominica\w+|dominia\w+|imove\w+ da uniao)|afetac\w+|desafetac\w+|inalienabilidade|imprescritibilidade|terrenos? de marinha|terras? devoluta|faixa de fronteira|concessao de uso
Intervenção do Estado na propriedade: desapropria\w+|servid\w+ administrativa|tombament\w+|requisicao administrativa|ocupac\w+ temporaria|limitac\w+ administrativa|intervencao do estado na propriedade|expropria\w+|retrocessao|utilidade publica|imissao provisoria
Acesso à informação e proteção de dados: acesso a informacao|12\.527|informac\w+ (?:sigilos|classificad|reservad|ultrassecret)\w*|transparencia (?:ativa|passiva)|\blgpd\b|13\.709|dados pessoais|protecao de dados
Anticorrupção: anticorrupcao|12\.846|acordo de leniencia|pessoa juridica .{0,40}atos lesivos|programa de integridade
''',
'Direito Civil':r'''
LINDB: \blindb\b|lei de introducao|vacatio legis|repristina\w+|conflito de leis|ultratividade|lei estrangeira|sucessao de estrangeiro|direito adquirido
Pessoas naturais: pessoa\w* natura\w+|personalidade (?:civil|juridica)|nascituro|capacidade (?:civil|de direito|de fato)|absolutamente incapaz\w*|relativamente incapaz\w*|emancipac\w+|ausencia|ausente|morte presumida|comoriencia|direitos? da personalidade|nome civil|direito a imagem|transgen
Pessoas jurídicas: pessoas? juridicas?|desconsideracao da personalidade|associac\w+|fundac\w+ (?:privada|de direito privado|particular)|teoria ultra vires
Domicílio: domicilio
Bens: bens (?:imove\w+|move\w+|fungive\w+|divisive\w+|acessorios|public\w+|consumive\w+|singulares|coletivos)|benfeitorias?|pertenc\w+|bem de familia|universalidade de (?:fato|direito)|frutos e produtos
Negócio jurídico: negocios? juridic\w+|condic\w+ (?:suspensiva|resolutiva)|encargo|reserva mental|nulidade|anulabilidade|anulavel|erro (?:substancial|essencial)|dolo (?:principal|acidental|de terceiro)|coac\w+|estado de perigo|lesao|fraude contra credores|simulac\w+|representac\w+|escada ponteana|vicios? (?:do|de) consentimento
Prescrição e decadência: prescri\w+|decaden\w+|prazo (?:prescricional|decadencial)
Prova: presuncao absoluta|confissao|ata notarial|prova do negocio|da prova
Obrigações: obrigac\w+|solidariedade|credor\w* solidari\w+|devedor\w* solidari\w+|dacao em pagamento|novac\w+|compensac\w+|confusao|remissao|imputacao do pagamento|sub-?rogac\w+|consignacao em pagamento|cessao de credito|assuncao de divida|inadimplement\w+|\bmora\b|clausula penal|arras|perdas e danos|juros|adimplemento|pagamento
Contratos em geral: contrat\w+ (?:em geral|preliminar|de adesao|aleatori\w+|bilatera\w+|unilatera\w+|atipic\w+)|formacao dos contratos|proposta|policitac\w+|oblato|vicios? redibitorio\w*|evicc\w+|boa-?fe objetiva|venire|supressio|surrectio|duty to mitigate|excec\w+ de contrato nao cumprido|onerosidade excessiva|estipulac\w+ em favor|promessa de fato de terceiro|resilic\w+|distrato|clausula resolutiva|funcao social do contrato|revisao contratual
Contratos em espécie: compra e venda|\btroca\b|permuta|doac\w+|donatari\w+|locac\w+|locatari\w+|inquilin\w+|comodat\w+|mutuo|mutuari\w+|deposit\w+|mandat\w+|comissao mercantil|corretagem|transporte|seguro|segurad\w+|fianca|fiador\w*|empreit\w+|prestacao de servico|transac\w+|constituicao de renda|jogo e aposta|retrovenda|preempcao|8\.245|alienacao fiduciaria|contrato estimatorio|agencia e distribuicao
Atos unilaterais: enriquecimento sem causa|pagamento indevido|gestao de negocios|promessa de recompensa|repeticao do indebito
Responsabilidade civil: responsabilidade civil|ato ilicito|dano\w* (?:mora\w+|estetic\w+|materia\w+|emergente|reflexo|existencia)|lucros cessantes|indeniza\w+|nexo (?:causal|de causalidade)|abuso de direito|legitima defesa|responsabilidade (?:objetiva|subjetiva|do incapaz|do empregador)|perda de uma chance|ricochete
Posse: posse|possuidor\w*|possessori\w+|esbulho|turbac\w+|interdito|detenc\w+|detentor|constituto possessorio
Propriedade: propriedade|usucapiao|registro (?:do titulo|imobiliario|de imoveis)|acessao|aluviao|avulsao|descoberta|achado do tesouro|tradicao|condomin\w+|direito\w* de vizinhanca|passagem forcada|propriedade (?:resoluvel|fiduciaria)|multipropriedade|incorporac\w+ imobiliaria|loteament
Direitos reais: direitos? rea\w+|usufrut\w+|servid\w+|superfici\w+|habitac\w+|promitente comprador|\blaje\b|enfiteuse|hipotec\w+|penhor|anticrese|direito de uso
Direito de família: casament\w+|matrimoni\w+|divorci\w+|separacao (?:judicial|de fato|obrigatoria)|regime de bens|comunhao (?:parcial|universal)|uniao estavel|companheir\w+|concubin\w+|parentesco|filiac\w+|paternidade|poder familiar|guarda|aliment\w+|tutela|tutor\w*|curatel\w+|interdic\w+|tomada de decisao apoiada|alienacao parental|adoc\w+|nubente\w*|conjuges?
Direito das sucessões: sucess\w+ (?:legitima|testamentaria|hereditaria|aberta)|heranca|herdeir\w+|testament\w+|testador\w*|legad\w+|legatari\w+|inventario|partilha|deserdac\w+|indignidade|jacente|vacante|codicil\w+|fideicomiss\w+|colac\w+|sonegados|de cujus|legitima dos
Registros públicos: registros? publicos?|6\.015|registro civil|averbac\w+|matricula do imovel
''',
'Direito Notarial e Registral':r'''
Delegação e regime dos notários e registradores: 8\.935|delegac\w+|delegatari\w+|interin\w+|prepost\w+|escrevente\w*|responsabilidade (?:civil )?dos notarios|infrac\w+ disciplinar\w*|fiscalizac\w+ (?:pelo|judiciari\w+)|corregedori\w+|teto remuneratorio|incompatibilidade
Emolumentos: emolumento\w*|10\.169|gratuidade dos atos|selo\w*
Tabelionato de notas: tabelionato de notas|tabeli\w+ de notas|escritura\w* publica\w*|ata notarial|reconhecimento de firma|autenticac\w+|procurac\w+ publica|testamento publico|e-?notariado|cartorio de notas
Protesto de títulos: protest\w+|9\.492|apontamento|distribuic\w+ de titulos|central de protesto
Registro civil das pessoas naturais: registro civil das pessoas naturais|registro civil de pessoas naturais|assento\w*|certidao de (?:nascimento|obito|casamento)|nubente\w*|habilitac\w+ para (?:o )?casamento|nome (?:social|registral)|prenome|naturalidade|nascid\w+|obito|filiacao socioafetiva|livro e
Registro de imóveis: registro\w* de imove\w+|matricula\w*|prenotac\w+|duvida registral|suscita\w+ (?:de )?duvida|registrador\w* de imove\w+|georreferenc\w+|retificac\w+ (?:de|da) area|continuidade|especialidade objetiva
Usucapião extrajudicial: usucapi\w+
Incorporação, loteamento e condomínio: incorporac\w+ imobiliari\w+|incorporador\w*|4\.591|loteament\w+|loteador\w*|6\.766|patrimonio de afetac\w+|convenc\w+ de condominio|multipropriedade
Regularização fundiária: regularizac\w+ fundiari\w+|reurb|13\.465|nucleo\w* urbano\w* informa\w+|legitimac\w+ (?:de posse|fundiaria)
Garantias imobiliárias: alienac\w+ fiduciaria|hipotec\w+|9\.514|consolidac\w+ da propriedade|execuc\w+ extrajudicial
Imóvel rural: imove\w* rura\w+|incra|ccir|estrangeir\w+ .{0,60}imove\w+ rura\w+|5\.709|faixa de fronteira
Títulos e documentos e pessoas jurídicas: registro de titulos e documentos|titulos e documentos|registro civil das? pessoas juridicas|notificac\w+ extrajudicia\w+
Apostilamento: apostil\w+|convencao da apostila
Conciliação e mediação: mediac\w+|conciliac\w+
Inventário e divórcio extrajudiciais: inventario\w*|divorci\w+|partilha\w*|adjudicac\w+ compulsoria
Normas do CNJ: provimento\w* (?:n\S* )?(?:cnj )?\d*|codigo nacional de normas|corregedoria nacional
''',
'Direito Processual Civil':r'''
Normas fundamentais e aplicação: normas fundamentais|principios? (?:do|da) (?:contraditorio|cooperacao|primazia|demanda|inercia|boa-?fe)|primazia (?:da resolucao|do julgamento) d[eo] merito|decisao surpresa|ordem cronologica|normas processuais|direito intertemporal|isolamento dos atos|lei processual
Jurisdição e ação: jurisdic\w+|condic\w+ da acao|legitimidade (?:ativa|passiva|extraordinaria|ad causam)|interesse (?:de agir|processual)|substituicao processual|elementos da acao|arbitragem|cooperacao (?:internacional|nacional)|carta rogatoria|limites da jurisdicao
Competência: competencia|incompetencia|conexao|continencia|prevencao do juizo|prorogacao|perpetuatio|foro (?:de eleicao|do domicilio|competente)|conflito de competencia
Partes e procuradores: capacidade (?:processual|postulatoria|de ser parte)|curador especial|litigancia de ma-?fe|honorarios (?:advocaticios|de sucumbencia|periciais)|sucumbencia|gratuidade (?:da|de) justica|justica gratuita|procurac\w+|deveres das partes|sucessao (?:processual|das partes)|despesas processuais|ato atentatorio
Litisconsórcio: litiscons\w+
Intervenção de terceiros: intervenc\w+ de terceiro|assisten\w+ (?:simples|litisconsorcial)|assistente simples|denunciac\w+ da lide|chamamento ao processo|amicus curiae|desconsideracao da personalidade|nomeacao a autoria|oposicao
Juiz, auxiliares, MP, Defensoria e Advocacia Pública: impediment\w+|suspeic\w+|poderes? do juiz|auxiliares da justica|conciliador\w*|mediador\w*|ministerio publico|defensoria publica|advocacia publica|fazenda publica .{0,40}(?:prazo|dobro)|oficial de justica|escriva
Atos processuais e prazos: atos? processua\w+|prazo\w* (?:processua\w+|em dobro|peremptori|dilatori|para)|contagem (?:do|dos|de) prazo|citac\w+|citad\w+|intimac\w+|carta precatoria|nulidade\w*|preclus\w+|segredo de justica|negocio\w* (?:juridic\w+ )?processua\w+|calendario processual|processo eletronico|dias uteis|valor da causa
Tutela provisória: tutela\w* (?:provisoria\w*|de urgencia|da evidencia|de evidencia|antecipada|cautelar|inibitoria)|estabilizac\w+ da tutela|liminar|periculum|fumus|perigo de dano|antecipacao (?:da|de|dos efeitos)
Formação, suspensão e extinção do processo: suspens\w+ do processo|extinc\w+ do processo|formacao do processo|sem resolucao d[eo] merito|perempcao|litispendencia|abandono da causa|desistencia da acao
Petição inicial e audiência de conciliação: peticao inicial|inicial|emenda (?:da|a)|inepcia|inepta|improcedencia liminar|pedid\w+ (?:alternativ|sucessiv|subsidiari|generic|implicit|cumulad)\w*|cumulacao de pedidos|audiencia de conciliacao|autor deve|aditar
Resposta do réu e revelia: contestac\w+|reconvenc\w+|revelia|revel\b|preliminar\w*|impugnac\w+ especificada|reconhecimento do pedido
Saneamento e julgamento conforme o estado: saneamento|saneador|julgamento (?:antecipado|conforme|parcial)|providencias preliminares|audiencia de instrucao
Provas: provas?|onus da prova|probatori\w+|testemunh\w+|perici\w+|perit\w+|depoimento pessoal|confiss\w+|ata notarial|exibicao de documento|inspecao judicial|fato notorio|producao antecipada
Sentença e coisa julgada: sentenca|coisa julgada|remessa necessaria|reexame necessario|extra petita|ultra petita|citra petita|liquidac\w+|fundamentacao das decisoes|limites objetivos|resolucao de merito|duplo grau
Cumprimento de sentença: cumprimento (?:de|da|provisorio|definitivo)|fase de cumprimento|multa de 10|astreintes|multa (?:diaria|cominatoria)|impugnacao ao cumprimento|art\. 523
Execução: execuc\w+|exequente|executad\w+|titulos? executiv\w+|penhor\w+|impenhora\w+|embargos (?:a execucao|do devedor|de terceiro)|expropriac\w+|adjudicac\w+|arrematac\w+|leilao|fraude (?:a|de) execucao|excecao de pre-?executividade|averbacao premonitoria|prescricao intercorrente|obrigacao de (?:fazer|pagar|entregar)
Execução contra a Fazenda e execução fiscal: execucao (?:fiscal|contra a fazenda)|6\.830|precatorio\w*|requisicao de pequeno valor|\brpv\b|certidao de divida ativa|fazenda publica
Procedimentos especiais: procedimento\w* especia\w+|acao monitoria|monitori\w+|consignacao em pagamento|acoes? possessorias?|reintegracao de posse|manutencao de posse|interdito proibitorio|divisao e demarcacao|dissolucao parcial|inventario|partilha|acoes? de familia|embargos de terceiro|oposicao|habilitac\w+|restauracao de autos|prestacao de contas|exigir contas|jurisdicao voluntaria|interdicao|acao de alimentos|despejo|usucapiao
Recursos: recurs\w+|apelac\w+|apelante|agravo\w*|embargos de (?:declaracao|divergencia)|embargos infringentes|juizo de (?:admissibilidade|retratacao)|efeito\w* (?:suspensivo|devolutivo|translativo)|preparo|desercao|tempestiv\w+|reformatio|fungibilidade recursal|repercussao geral|prequestion\w+|contrarrazoes
Precedentes e processos nos tribunais: precedent\w+|incidente de (?:resolucao|assuncao|arguicao)|\birdr\b|recursos? repetitiv\w+|demandas repetitivas|sumula\w* vinculante|acao rescisoria|rescisori\w+|reclamac\w+|arguicao de inconstitucionalidade|homologacao de (?:decisao|sentenca) estrangeira|distinguishing|overruling|art\. 927|relator
Mandado de segurança, ação popular e habeas data: mandado de (?:seguranca|injuncao)|12\.016|autoridade coatora|direito liquido e certo|acao popular|4\.717|habeas data
Processo coletivo: acao civil publica|acoes? coletivas?|processo coletivo|tutela coletiva|direitos? (?:difusos|coletivos|individuais homogeneos)|7\.347|termo de ajustamento|inquerito civil|legitimados? coletiv
Juizados especiais: juizad\w+ especia\w+|9\.099|10\.259|12\.153|turma recursal
''',
'Direito Penal':r'''
Princípios e fontes: principio\w* (?:da|do|penai\w*)|bem juridico|insignificancia|intervencao minima|fragmentariedade|ofensividade|lesividade|adequacao social|legalidade|anterioridade|escolas? penai|direito penal do inimigo|garantismo|velocidades
Aplicação da lei penal: lei penal (?:no|mais|excepcional|temporaria|em branco)|abolitio|novatio|ultratividade|retroativ\w+|tempo do crime|lugar do crime|territorialidade|extraterritorial\w+|norma penal em branco|crime continuado .{0,30}lei|conflito aparente|consuncao|especialidade|subsidiariedade|pena cumprida no estrangeiro
Fato típico: fato tipico|tipicidade|tipo (?:penal|objetivo|subjetivo)|conduta|nexo (?:causal|de causalidade)|relacao de causalidade|imputacao objetiva|dolo|dolos\w+|culpos\w+|culpa (?:consciente|inconsciente|impropria)|preterdolos\w+|omissiv\w+|omissao (?:impropria|propria|penalmente)|garantidor|resultado naturalistico|crimes? (?:formal|formais|material|materiais|de mera conduta|de perigo|permanente\w*|instantane\w+)
Tentativa, desistência e arrependimento: tentativa|tentad\w+|desistencia voluntaria|arrependimento (?:eficaz|posterior)|crime impossivel|iter criminis|atos? preparatori\w+|consumac\w+
Ilicitude: ilicitude|antijuridic\w+|legitima defesa|estado de necessidade|estrito cumprimento|exercicio regular|consentimento do ofendido|excludentes?
Culpabilidade: culpabilidade|imputab\w+|inimputa\w+|semi-?imputa\w+|embriaguez|exigibilidade|inexigibilidade|coacao (?:moral|irresistivel)|obediencia hierarquica|potencial consciencia|emocao
Erro: erro (?:de tipo|de proibicao|sobre|na execucao)|aberratio|descriminantes? putativas?
Concurso de pessoas: concurso de (?:pessoas|agentes)|coautor\w*|participe\w*|participacao (?:de menor|dolosamente|em crime)|autoria (?:mediata|colateral|incerta)|dominio do fato|teoria (?:monista|unitaria)|comunicab
Penas e aplicação: dosimetria|penas? (?:privativa|restritiva|base|de multa|de reclusao|de detencao)|aplicacao da pena|circunstancias (?:judiciais|agravantes|atenuantes)|agravantes?|atenuantes?|reincid\w+|maus antecedentes|regime (?:inicial|fechado|semiaberto|aberto)|causas? de (?:aumento|diminuicao)|confissao espontanea|detracao|remicao|progress\w+
Concurso de crimes: concurso (?:material|formal|de crimes)|crime continuado|continuidade delitiva|exasperac\w+
Suspensão da pena, livramento e efeitos da condenação: \bsursis\b|suspensao condicional da pena|livramento condicional|efeitos? da condenacao|reabilitacao
Medida de segurança: medidas? de seguranca|periculosidade|tratamento ambulatorial
Extinção da punibilidade: extinc\w+ da punibilidade|prescric\w+|prescrev\w+|decadencia|perempcao|indulto|anistia|graca|perdao (?:judicial|do ofendido)|renuncia
Ação penal: acao penal|representacao do ofendido|queixa
Crimes contra a vida: homicidi\w+|feminicidi\w+|suicidio|infanticidi\w+|abort\w+|crimes? contra a vida|matou
Lesões corporais e periclitação: lesao corporal|lesoes corporais|omissao de socorro|maus-?tratos|perigo de contagio|abandono de incapaz|\brixa\b|exposicao .{0,20}perigo
Crimes contra a honra e a liberdade: calunia|difamac\w+|injuria\w*|crimes? contra a honra|constrangimento ilegal|ameaca|sequestro|carcere privado|condicao analoga|trafico de pessoas|violacao de (?:domicilio|correspondencia)|perseguicao|stalking|invasao de dispositivo|violencia psicologica
Crimes contra o patrimônio: furt\w+|roub\w+|latrocini\w+|extors\w+|estelionat\w+|apropriac\w+ indebita|receptac\w+|crime de dano|crimes? contra o patrimonio|escusas? absolutori\w+|esbulho possessorio|fraude eletronica
Crimes contra a dignidade sexual: estupr\w+|dignidade sexual|importunac\w+ sexual|assedio sexual|vulneravel|violacao sexual|prostituic\w+|exploracao sexual|atos? libidinos\w+
Crimes contra a família e a organização do trabalho: bigamia|abandono (?:material|intelectual)|crimes? contra (?:a familia|a organizacao do trabalho|a propriedade imaterial)|violacao de direito autoral|registro de filho alheio
Crimes contra a incolumidade, a saúde e a paz públicas: incendio|explosao|incolumidade publica|saude publica|epidemia|charlatanism\w+|curandeirism\w+|exercicio ilegal da medicina|associacao criminosa|incitacao ao crime|apologia|milicia privada|paz publica|falsificacao .{0,40}(?:medicament|terapeutic)
Crimes contra a fé pública: moeda falsa|falsidade (?:ideologica|material|documental)|falsific\w+ de (?:documento|selo|papel)|documento (?:falso|public\w+|particular)|uso de documento|falsa identidade|fe publica|atestado (?:medico )?falso|certames? de interesse|adulteracao de sinal
Crimes contra a administração pública: peculato|concussao|corrupc\w+|prevaricac\w+|condescendencia|advocacia administrativa|excesso de exacao|violacao de sigilo funcional|funcionari\w+ public\w+|resistencia|desobediencia|desacato|trafico de influencia|contrabando|descaminho|crimes? contra a administracao|usurpacao de funcao|insercao de dados|sonegac\w+ de contribuicao
Crimes contra a administração da Justiça: falso testemunho|falsa pericia|denunciac\w+ caluniosa|comunicacao falsa|autoacusacao|coacao no curso|exercicio arbitrario|fraude processual|favorecimento (?:pessoal|real)|patrocinio infiel|exploracao de prestigio|evasao|fuga de pess|administracao da justica|motim
Crimes contra as finanças públicas e em licitações: financas publicas|ordenac\w+ de despesa|frustrac\w+ do carater|crimes? (?:em|de|nas) licitac\w+|contratacao direta ilegal|operacao de credito
Crimes contra o Estado democrático: estado democratico|golpe de estado|abolicao violenta|soberania nacional
''',
'Direito Processual Penal':r'''
Princípios e aplicação da lei processual: principios?|sistema (?:acusatorio|inquisitivo|misto)|lei processual penal|nemo tenetur|presuncao de inocencia|juiz das garantias|direito ao silencio|autoincriminacao|contraditorio
Inquérito policial e investigação: inquerito\w*|investigac\w+|indiciament\w+|indiciado|autoridade policial|delegad\w+ de policia|arquivament\w+|notitia criminis|delatio|procedimento investigatorio|termo circunstanciado|relatorio final|diligencias
Ação penal: acao penal|acoes penais|denuncia|queixa|represent\w+|legitimidade para|perempcao|renuncia|perdao|justa causa|aditamento|obrigatoriedade|oportunidade|requisicao do ministro
Acordo de não persecução penal: nao persecucao|\banpp\b|suspensao condicional do processo|transacao penal
Ação civil ex delicto: ex delicto|reparacao do dano|acao civil|valor minimo
Competência: competencia|incompetencia|prerrogativa de (?:foro|funcao)|foro por|conexao|continencia|justica (?:federal|estadual|militar|eleitoral)|lugar da infracao|prevenc\w+|desaforamento|conflito de
Questões e processos incidentes: questoes? prejudicia\w+|excec\w+|suspeic\w+|impediment\w+|litispendencia|incidente de|insanidade mental|falsidade documental|restituic\w+ de coisas|coisas apreendidas
Medidas assecuratórias: medidas? assecuratori\w+|sequestro|arresto|hipoteca legal|alienacao antecipada|bloqueio de bens
Provas: prov(?:a|as)\b|ilicit\w+|frutos da arvore|corpo de delito|exame\w* (?:de corpo|perici)|perici\w+|perit\w+|interrogatori\w+|confiss\w+|testemunh\w+|depoiment\w+|reconheciment\w+ (?:de|pessoal|fotografico)|acareac\w+|busca (?:e apreensao|pessoal|domiciliar|veicular)|cadeia de custodia|onus da prova|ofendid\w+
Interceptação e colaboração premiada: intercepta\w+|9\.296|escuta|colaborac\w+ premiada|colaborador\w*|delacao|infiltra\w+|quebra de sigilo|acao controlada
Prisão em flagrante: flagran\w+|audiencia de custodia|apresentacao espontanea|nota de culpa
Prisão preventiva e temporária: preventiva|prisao temporaria|7\.960|garantia da ordem publica|prisao cautelar|decretacao da prisao|prisao domiciliar|prisoes?
Liberdade provisória, fiança e cautelares: liberdade provisoria|fianca|afianca\w+|inafianca\w+|medidas? cautelar\w*|monitoracao eletronica|relaxamento
Sujeitos do processo: assisten\w+ (?:de|da) acusacao|defensor\w*|curador|sujeitos? (?:do processo|processua)|juiz|ministerio publico|querelante|querelado
Citação e intimação: citac\w+|citad\w+|intimac\w+|edital|carta (?:precatoria|rogatoria)
Procedimentos: procedimento (?:comum|ordinario|sumario|especial|sumarissimo)|rito|absolvicao sumaria|resposta a acusacao|audiencia de instrucao|rejeicao da denuncia|recebimento da denuncia|alegacoes finais|crimes? (?:funciona\w+|contra a honra)|funcionario publico
Tribunal do júri: tribunal do juri|\bjuri\b|jurad\w+|pronuncia|impronuncia|quesit\w+|conselho de sentenca|plenario
Sentença: sentenca|emendatio|mutatio|correlacao|absolv\w+|coisa julgada|condenator\w+
Nulidades: nulidades?|nul[oa]s?|prejuizo
Recursos: recurs\w+|apelac\w+|agravo|embargos|carta testemunhavel|reformatio|razoes recursais|efeito extensivo
Habeas corpus e revisão criminal: habeas corpus|revisao criminal|mandado de seguranca|paciente
Juizados especiais criminais: juizad\w+ especia\w+|9\.099|menor potencial ofensivo|composicao (?:civil|dos danos)
Execução penal: execucao (?:penal|da pena)|7\.210|progressao|falta grave|livramento condicional|preso\w*|apenad\w+
''',
'Legislação Penal Especial':r'''
Lei de Drogas: drogas?|entorpecente\w*|11\.343|trafico (?:de|ilicito|privilegiado)|usuario
Organização criminosa: organizac\w+ criminosa\w*|12\.850|colaborac\w+ premiada|infiltrac\w+|acao controlada
Lavagem de dinheiro: lavagem|9\.613|ocultac\w+ de bens|coaf
Crimes hediondos: hediond\w+|8\.072
Tortura: tortura\w*|9\.455
Abuso de autoridade: abuso de autoridade|13\.869|4\.898
Estatuto do Desarmamento: arma\w* de fogo|desarmamento|10\.826|munic\w+|\bporte\b|sinarm
Lei Maria da Penha: maria da penha|11\.340|violencia domestica|medidas? protetiva\w*
Estatuto da Criança e do Adolescente: crianca|adolescente|8\.069|ato infracional|pornograf\w+|13\.431
Crimes ambientais: ambienta\w+|9\.605|fauna|flora|pesca|poluic\w+
Crimes de trânsito: transito|9\.503|veiculo automotor|homicidio culposo na direcao
Crimes tributários e contra a ordem econômica: ordem (?:tributaria|economica)|8\.137|tribut\w+|sonegac\w+|cartel|8\.176
Sistema financeiro e mercado de capitais: sistema financeiro|7\.492|gestao (?:fraudulenta|temeraria)|evasao de divisas|mercado de capitais|6\.385
Racismo e preconceito: racismo|preconceito|7\.716|racial|discriminac\w+
Terrorismo: terroris\w+|13\.260
Execução penal: execucao penal|7\.210|progressao|preso\w*|estabelecimento\w* pena\w+|remic\w+|regime disciplinar diferenciado|falta grave
Interceptação telefônica: intercepta\w+|9\.296|escuta ambiental
Estatuto da Pessoa Idosa: idos\w+|10\.741
Pessoa com deficiência: deficiencia|13\.146|7\.853
Crimes contra o consumidor: consumidor|consumo
Crimes em licitações: licita\w+
Crimes eleitorais: eleitora\w+
Crimes falimentares: falencia|falimentar\w*|recuperacao judicial
Contravenções penais: contravenc\w+|3\.688|jogo do bicho|jogos? de azar
Crimes informáticos: dispositivo informatico|informatic\w+|cibernetic\w+
Juizados especiais criminais: juizad\w+ especia\w+|9\.099|menor potencial
Identificação criminal: identificac\w+ criminal|12\.037|perfil genetico
Investigação criminal: investigacao criminal|12\.830|delegado de policia
Proteção a testemunhas: protecao a (?:testemunhas|vitimas)|9\.807
Propriedade intelectual: propriedade (?:industrial|intelectual)|direitos? autora\w+|programa de computador
''',
'Direito Tributário':r'''
Conceito e espécies de tributo: conceito de tributo|especies? (?:de tributo|tributari)\w*|taxas?\b|contribuic\w+ de melhoria|emprestimos? compulsori\w+|natureza juridica .{0,20}tribut|\bcide\b|tarifa|tributo
Competência tributária: competencia tributaria|capacidade tributaria|competencia (?:residual|para instituir)|bitributac\w+|bis in idem
Limitações ao poder de tributar: anterioridade|noventena|nonagesimal|irretroatividade|isonomia|confisco|legalidade tributaria|liberdade de trafego|limitac\w+ (?:ao|constituciona)|nao cumulatividade|capacidade contributiva
Imunidades: imun\w+
Legislação tributária e interpretação: legislacao tributaria|normas complementares|interpretac\w+|analogia|equidade|vigencia|tratados?
Obrigação tributária: obrigac\w+ (?:tributaria|principal|acessoria)|fato gerador|hipotese de incidencia|elisao|evasao fiscal|domicilio tributario|base de calculo|aliquota\w*
Sujeição passiva e responsabilidade: responsabilidade|responsavel|sujeito passivo|contribuinte\w*|solidari\w+|sucess\w+|substituic\w+ tributaria|denuncia espontanea|socio.gerente|terceiros
Crédito tributário e lançamento: lancament\w+|constituic\w+ do credito|autolancamento|homologac\w+|revisao de oficio
Suspensão do crédito tributário: suspens\w+ da exigibilidade|suspens\w+ do credito|moratoria|parcelament\w+|deposito (?:do montante|integral)
Extinção do crédito tributário: extinc\w+ do credito|prescric\w+|decadencia|compensac\w+|remiss\w+|transac\w+|repetic\w+ (?:do|de) indebito|restituic\w+|dacao em pagamento|conversao .{0,15}renda
Exclusão do crédito tributário: isenc\w+|anistia|exclus\w+ do credito
Garantias e privilégios: garantias e privilegios|preferencia do credito|privilegi\w+|indisponibilidade
Administração tributária e dívida ativa: administracao tributaria|fiscalizac\w+|divida ativa|\bcda\b|certid\w+|sigilo fiscal
Processo tributário: execucao fiscal|6\.830|embargos|excecao de pre|acao (?:anulatoria|declaratoria)|medida cautelar fiscal|mandado de seguranca|consignac\w+|processo administrativo (?:fiscal|tributario)
ICMS: \bicms\b|circulacao de mercadorias|convenio\w* .{0,30}icms|\bconfaz\b|lei kandir
ISS: \biss(?:qn)?\b|servicos de qualquer natureza|lei complementar .{0,6}116
IPTU, ITR e ITBI: \biptu\b|\bitr\b|\bitbi\b|predial|transmissao .{0,20}imove
ITCMD e IPVA: \bitc[md]+\b|\bipva\b|causa mortis|veiculos automotores
Imposto de renda: imposto (?:de|sobre a) renda|\birp[fj]\b|\birrf\b|\bcsll\b|lucro (?:real|presumido|arbitrado)
IPI, II, IE e IOF: \bipi\b|\biof\b|imposto de (?:importacao|exportacao)|industrializad\w+|aduaneir\w+
PIS, Cofins e contribuições: \bpis\b|\bcofins\b|contribuic\w+ (?:socia\w+|previdenciaria\w*|de intervencao|de interesse)
Reforma tributária: \bibs\b|\bcbs\b|imposto seletivo|comite gestor|emenda constitucional .{0,8}132|214/2025
Simples Nacional: simples nacional|123/2006|microempresas?
Repartição de receitas: reparticao (?:de|das) receitas|fundos? de participacao|\bfpm\b|\bfpe\b
Crimes contra a ordem tributária: ordem tributaria|8\.137|sonegacao
''',
'Direito do Trabalho':r'''
Princípios e fontes: principios?|fontes|primazia da realidade|irrenunciabilidade|norma mais favoravel|condicao mais benefica
Relação de emprego e contrato: relac\w+ de emprego|vinculo (?:de emprego|empregaticio)|contrato (?:de trabalho|individual|por prazo|intermitente|de experiencia)|empregad\w+|subordinac\w+|estagi\w+|trabalho (?:temporario|avulso|autonomo|voluntario)|carteira de trabalho|\bctps\b|domestic\w+|rural
Empregador e grupo econômico: empregador\w*|grupo economico|sucessao de empregadores|poder (?:diretivo|disciplinar|de direcao)
Terceirização: terceiriza\w+|6\.019|tomador\w* de servico
Alteração, suspensão e interrupção: alterac\w+ (?:do contrato|contratua)|jus variandi|transferenc\w+|suspens\w+|interrupc\w+
Duração do trabalho: jornada|horas? (?:extras?|extraordinari|in itinere)|banco de horas|intervalo\w*|descanso semanal|repouso|sobreaviso|turnos? ininterrupt|trabalho noturno|adicional noturno|compensacao de|teletrabalho
Férias: ferias
Remuneração e salário: salari\w+|remunerac\w+|equiparac\w+|13\.|decimo terceiro|gratificac\w+|comiss\w+|gorjeta\w*|desconto\w*|participacao nos lucros|salario.familia
FGTS: \bfgts\b|fundo de garantia|8\.036
Extinção do contrato: rescis\w+|justa causa|aviso.previo|dispensa|demiss\w+|despedida|verbas rescisorias|extinc\w+ do contrato|falta grave|seguro.desemprego
Estabilidade e garantia de emprego: estabilidade|garantia (?:de|no) emprego|gestante|dirigente sindical|\bcipa\b|reintegra\w+
Segurança e medicina do trabalho: insalubr\w+|periculos\w+|seguranca (?:e|do)|acidente\w* de trabalho|\bepi\b|norma\w* regulamentadora
Proteção do trabalho da mulher e do menor: trabalho da mulher|licenca.maternidade|menor|aprendi\w+|trabalho infantil
Direito coletivo do trabalho: sindica\w+|convenc\w+ coletiva\w*|acord\w+ coletiv\w+|negociac\w+ coletiva|greve|lockout|categoria (?:profissional|diferenciada)|contribuicao (?:sindical|assistencial)
Dano moral e responsabilidade: dano\w* (?:moral|extrapatrimonial)\w*|assedio|responsabilidade
Prescrição e decadência: prescri\w+|decadencia
Direito processual do trabalho: reclamac\w+ trabalhista|reclamante|recurso (?:ordinario|de revista)|agravo de peticao|dissidio|vara do trabalho|audiencia|preposto|deposito recursal|jus postulandi|execucao|inquerito judicial
''',
'Direito Previdenciário':r'''
Seguridade social: seguridade social|saude|assistencia social|\bloas\b|beneficio de prestacao continuada|\bbpc\b|8\.742|historico|eloy chaves|universalidade|seletividade|equidade na forma
Regime geral: segurados e dependentes: segurad\w+|dependent\w+|contribuinte individual|empregado domestico|facultativ\w+|filiac\w+|inscric\w+|qualidade de segurado|periodo de graca|trabalhador avulso
Custeio e contribuições: custeio|contribuic\w+|salario.de.contribuic\w+|8\.212|receita bruta|empresa\b|rat\b|decadencia .{0,20}contribuic|arrecadac\w+|retencao
Carência e cálculo do benefício: carencia|salario.de.beneficio|renda mensal|fator previdenciario|periodo basico|reajust\w+
Aposentadorias: aposentador\w+|incapacidade permanente|invalidez|tempo de contribuicao|especial|idade minima|regra\w* de transicao
Auxílios e salários: auxilio.\w+|auxilio (?:doenca|acidente|reclusao)|incapacidade temporaria|salario.(?:maternidade|familia)|acidente do trabalho|reabilitac\w+
Pensão por morte: pensao|pensionista
Acumulação, decadência e prescrição: acumulac\w+|decadencia|prescric\w+|revisao do beneficio|desaposentacao
Contagem recíproca: contagem reciproca|compensac\w+ (?:financeira|previdenciaria)|certidao de tempo
Regime próprio dos servidores: regimes? propri\w+|\brpps\b|9\.717|10\.887|art\. 40|servidor\w*|abono de permanencia|unidade gestora
Previdência complementar: complementar|entidade\w* (?:fechada|aberta)|108/2001|109/2001|12\.618|patrocinador\w*|\bprevic\b|plano\w* de beneficio|contribuicao definida
Processo e crimes previdenciários: recurso (?:administrativo|ordinario)|conselho de recursos|\bcrps\b|justica federal|requerimento administrativo|crime\w*|apropriacao indebita previdenciaria|estelionato
''',
'Direito Empresarial':r'''
Empresário e estabelecimento: empresari\w+|atividade empres\w+|estabelecimento|trespasse|nome empresarial|registro (?:de empresa|publico)|junta comercial|escriturac\w+|livros? (?:empresaria|comerciai)|preposto\w*|eireli
Teoria geral das sociedades: sociedade\w* (?:simples|em comum|em conta|personificad|nao personificad|em nome coletivo|em comandita|cooperativa|unipessoal|estrangeir)\w*|desconsiderac\w+|dissoluc\w+|soci\w+ remiss\w+|coligad\w+
Sociedade limitada: limitada|quotas?|quotista\w*|cotas
Sociedade anônima: anonima|companhia\w*|6\.404|ac(?:ao|oes) (?:ordinari|preferencia)\w*|acionista\w*|debentur\w+|assembleia.geral|conselho (?:de administracao|fiscal)|bonus de subscricao|dividend\w+|mercado de capitais|valores mobiliarios
Operações societárias: fus\w+|cis\w+ (?:parcial|total|da)|incorporac\w+ de|transformac\w+ (?:da|de) sociedade
Títulos de crédito: titulos? de credito|cheque|nota promissoria|letra de cambio|duplicata|endoss\w+|aval\w*|protest\w+|cedula de credito|aceite|cartular\w+
Recuperação judicial e falência: recuperac\w+ (?:judicial|extrajudicial)|falen\w+|falid\w+|11\.101|administrador judicial|massa falida|creditos? (?:extraconcursa|quirografari)\w*|plano de recuperacao
Propriedade industrial: propriedade (?:industrial|intelectual)|patente\w*|marca\w*|9\.279|desenho industrial|modelo de utilidade|invenc\w+|\binpi\b
Contratos empresariais: franqui\w+|faturizac\w+|factoring|leasing|arrendamento mercantil|alienacao fiduciaria|contrato\w* (?:bancario|empresaria|de seguro)\w*|representac\w+ comercial|cartao de credito|joint venture
Microempresa e empresa de pequeno porte: microempres\w+|pequeno porte|123/2006
Direito da concorrência: concorrencia|\bcade\b|12\.529|ato de concentracao|cartel
''',
'Direito Ambiental':r'''
Princípios: principio\w*|poluidor.pagador|precauc\w+|prevenc\w+|usuario.pagador|desenvolvimento sustentavel|intergeracional
Proteção constitucional e competências: competencia\w*|art\. 225|constituicao|lei complementar .{0,5}140|140/2011
Política Nacional do Meio Ambiente: politica nacional do meio ambiente|6\.938|\bsisnama\b|\bconama\b|instrumentos da politica|zoneamento
Licenciamento e estudo de impacto: licenc\w+|\beia\b|\brima\b|impacto ambiental|audiencia publica|15\.190
Código Florestal: florestal|12\.651|preservacao permanente|reserva legal|\bcar\b|cadastro ambiental|supressao de vegetacao|\bpra\b
Unidades de conservação: unidades? de conservacao|9\.985|\bsnuc\b|parque nacional|estacao ecologica|compensacao ambiental|zona de amortecimento|reserva (?:biologica|extrativista|particular)
Responsabilidade ambiental: responsabilidade|dano ambiental|reparac\w+|risco integral|propter rem
Crimes e infrações ambientais: crime\w*|9\.605|infrac\w+|6\.514|sanc\w+|auto de infracao|multa
Recursos hídricos: recursos hidricos|9\.433|agua\w*|outorga|bacia hidrografica|comite\w* de bacia
Resíduos sólidos e saneamento: residuos solidos|12\.305|logistica reversa|saneamento|11\.445|agrotoxico\w*
Biodiversidade e povos tradicionais: biodiversidade|patrimonio genetico|13\.123|mata atlantica|11\.428|comunidades tradicionais|transgenic\w+|biosseguranca|11\.105|fauna|quilombola|indigena\w*
Mudanças climáticas: climatic\w+|carbono|efeito estufa|acordo de paris
Tutela processual: acao civil publica|acao popular|inquerito civil|ajustamento de conduta
''',
'Direito do Consumidor':r'''
Conceitos e relação de consumo: consumidor (?:por equiparacao|e toda|final)|fornecedor|relac\w+ de consumo|conceito|teoria (?:finalista|maximalista)|aplicac\w+ do (?:cdc|codigo)|vulnerabilidade|sumula
Direitos básicos: direitos basicos|inversao do onus|politica nacional das relacoes
Responsabilidade pelo fato e pelo vício: fato do (?:produto|servico)|vicio\w*|responsabilidade|defeit\w+|recall|garantia
Decadência e prescrição: decad\w+|prescri\w+
Desconsideração da personalidade jurídica: desconsiderac\w+
Oferta e publicidade: oferta|publicidade|propaganda|enganosa|abusiva
Práticas abusivas e cobrança: praticas? abusiv\w+|venda casada|cobranca|repeticao|orcamento
Bancos de dados e cadastros: banco\w* de dados|cadastro\w*|negativac\w+|inscric\w+|cadastro positivo|serasa|\bspc\b
Proteção contratual: clausulas? abusiva\w*|contrat\w+|arrependimento|adesao|superendividamento|14\.181
Planos de saúde: plano\w* de saude|9\.656|operadora
Defesa em juízo e sanções: acao coletiva|coletiv\w+|difusos|sanc\w+|procon|\bsndc\b|crime\w*|multa
''',
'Direito Eleitoral':r'''
Justiça Eleitoral: justica eleitoral|tribunal (?:superior|regional) eleitoral|\btse\b|\btres?\b|juiz\w* eleitora\w+|junta\w* eleitora\w+|zona eleitoral
Alistamento e domicílio eleitoral: alistament\w+|titulo de eleitor|domicilio eleitoral|transferencia|revisao do eleitorado|biometri\w+
Elegibilidade e inelegibilidade: inelegi\w+|elegibi\w+|ficha limpa|64/1990|desincompatibiliz\w+
Partidos políticos: partid\w+|9\.096|fidelidade partidaria|fundo partidario|federac\w+
Registro de candidatura: registro (?:de|da) candidat\w+|convenc\w+|coligac\w+|candidatura
Propaganda eleitoral: propaganda|horario eleitoral|pesquisa\w* eleitora\w+|debate|direito de resposta
Arrecadação e prestação de contas: prestac\w+ de contas|arrecadac\w+|doac\w+|gastos? eleitora\w+|fundo especial
Condutas vedadas e abuso de poder: condutas? vedada\w*|abuso d[eo] poder|captac\w+ ilicita|compra de votos
Votação, apuração e diplomação: votac\w+|apurac\w+|urna\w*|diplomac\w+|mesari\w+|mesa\w* receptora\w*|quociente|proporciona\w+
Ações e recursos eleitorais: acao de (?:impugnacao|investigacao)|\baije\b|\baime\b|\bairc\b|recurso\w*|representac\w+
Crimes eleitorais: crime\w*
''',
'Direitos Humanos':r'''
Teoria geral e evolução: gerac\w+|dimens\w+|universal(?:idade|ismo)|relativismo|indivisibilidade|historic\w+|conceito|jusnatural
Sistema global: declaracao universal|pacto internacional|nacoes unidas|\bonu\b|conselho de direitos humanos|comite
Sistema interamericano: interamerican\w+|convencao americana|pacto de sao jose|corte interamericana|comissao interamericana|belem do para
Incorporação dos tratados: tratado\w*|incorporac\w+|supralegal\w*|controle de convencionalidade|status (?:de|constitucional)
Pessoas com deficiência: deficien\w+|13\.146|acessibilidade
Igualdade racial e povos tradicionais: racia\w+|racismo|negr\w+|quilombola\w*|indigena\w*|ciganos?|12\.288
Mulheres e gênero: mulher\w*|genero|lgbt\w*|homofobia|transgen\w*|\bcedaw\b|maria da penha
Criança, adolescente e pessoa idosa: crianca\w*|adolescente\w*|idos[oa]\w*
Refugiados e migrantes: refugi\w+|migra\w+|asilo|9\.474|13\.445
Pessoas privadas de liberdade e tortura: tortura|privad\w+ de liberdade|preso\w*|uso da forca|mandela|penitenciari\w+
Programa e política nacional: programa nacional|\bpndh\b|educacao em direitos|plano nacional|populac\w+ em situacao de rua
''',
'Direito da Criança e do Adolescente':r'''
Direitos fundamentais: direitos fundamentais|liberdade|convivencia|vida e saude|educac\w+|profissionaliz\w+|prioridade absoluta|protecao integral
Família natural e substituta: familia\w*|guarda|tutela|adoc\w+|adota\w+|poder familiar|acolhiment\w+
Prevenção: prevenc\w+|viaj\w+|autorizacao (?:judicial|para)|produtos e servicos|diversoes
Política e entidades de atendimento: politica de atendimento|entidade\w* de atendimento|conselho\w* (?:municipal|dos direitos|nacional)|fundo
Medidas de proteção: medidas? (?:de protecao|protetiva)\w*|medidas? pertinentes aos pais
Ato infracional e medidas socioeducativas: ato infracional|socioeducativ\w+|internac\w+|semiliberdade|liberdade assistida|remissao|\bsinase\b|12\.594
Conselho Tutelar: conselh\w+ tutelar\w*
Acesso à Justiça e procedimentos: recurso\w*|procedimento\w*|justica da infancia|competencia|ministerio publico|advogado
Crimes e infrações: crime\w*|infrac\w+ administrativa\w*|pornograf\w+
Escuta especializada: 13\.431|escuta especializada|depoimento especial|primeira infancia|13\.257
''',
'Direito Financeiro':r'''
Princípios orçamentários: principio\w*|anualidade|exclusividade|unidade orcamentaria|nao afetac\w+
PPA, LDO e LOA: plano plurianual|\bppa\b|\bldo\b|\bloa\b|diretrizes orcamentarias|lei orcamentaria|orcament\w+|emendas?
Receita pública: receita\w*
Despesa pública: despesa\w*|empenho|liquidac\w+|restos a pagar|precatori\w+
Créditos adicionais: credito\w* (?:adiciona|suplementar|especia|extraordinari)\w*
Lei de Responsabilidade Fiscal: responsabilidade fiscal|101/2000|limite\w*|renuncia de receita|gestao fiscal|\blrf\b
Dívida e crédito público: divida|operac\w+ de credito|credito publico|antecipac\w+ de receita
Fiscalização e controle: tribuna\w+ de contas|controle|fiscalizac\w+
Normas gerais e competência: 4\.320|normas gerais|competencia
''',
'Administração Financeira e Orçamentária':r'''
Orçamento público e princípios: principio\w*|orcamento (?:publico|programa|base zero|participativo|tradicional|impositivo)|funcoes? do orcamento|tecnicas? orcamentaria\w*
PPA, LDO e LOA: plano plurianual|\bppa\b|\bldo\b|\bloa\b|diretrizes orcamentarias|lei orcamentaria|orcamento fiscal|anexo de metas
Ciclo e processo orçamentário: ciclo orcamentario|processo orcamentario|elaborac\w+ da proposta|proposta orcamentaria|emenda\w*|sistema de planejamento|\bsiop\b
Classificações orçamentárias: classificac\w+|funcional.programatica|elemento de despesa|modalidade de aplicacao|fonte de recurso\w*|categoria economica|natureza da (?:despesa|receita)
Receita pública: receita\w*|arrecadac\w+|recolhimento|lancamento|previsao
Despesa pública: despesa\w*|empenh\w+|liquidac\w+|pagamento
Restos a pagar e exercícios anteriores: restos a pagar|exercicios anteriores
Créditos adicionais: credito\w* (?:adiciona|suplementar|especia|extraordinari)\w*
Programação e execução financeira: programac\w+ financeira|descentraliz\w+|cota|provisao|repasse|sub-?repasse|conta unica|contingenciamento|limitac\w+ de empenho|suprimento\w* de fundos
Lei de Responsabilidade Fiscal: responsabilidade fiscal|\blrf\b|101/2000|despesa\w* com pessoal|renuncia de receita|receita corrente liquida|relatorio (?:resumido|de gestao fiscal)|metas fiscais
Dívida pública: divida|operac\w+ de credito
Siafi e sistemas: \bsiafi\b|\bsiasg\b|\bscdp\b|ordem bancaria
''',
'Administração Geral e Pública':r'''
Teorias da administração: teoria\w* (?:da|das|classica|cientifica|administrativ|contingencia|burocr|comportament|sistem|neoclass)\w*|abordage\w+|taylor|fayol|weber|escola (?:classica|das relacoes)|hawthorne|administracao cientifica
Planejamento e estratégia: planejamento|estrateg\w+|\bswot\b|missao|visao|cenarios?|balanced scorecard|\bbsc\b|mapa estrategico|administracao por objetivos|\bporter\b|matriz (?:bcg|ansoff)
Organização e estrutura: estrutura\w* organizaciona\w+|departamentalizac\w+|estrutura (?:matricial|funcional|linear|divisional)|amplitude de controle|organogram\w+|centralizac\w+|descentralizac\w+|cadeia de comando
Direção, liderança e motivação: lideran\w+|lider\w*|motivac\w+|maslow|herzberg|mcgregor|vroom|comunicac\w+ (?:organizacional|interpessoal)|grid gerencial|expectativ\w+
Controle e indicadores: controle|indicador\w*|desempenho organizacional|eficacia|efetividade|avaliac\w+ de resultados|metas?
Gestão de pessoas: gestao de pessoas|recursos humanos|recrutament\w+|selec\w+ de pessoa\w+|treinament\w+|desenvolvimento de pessoas|avaliac\w+ de desempenho|competencias?|cargos e salarios|clima organizacional|qualidade de vida|absenteismo|rotatividade|equipe\w*|conflito\w*|remunerac\w+
Cultura e comportamento organizacional: cultura organizacional|comportamento organizacional|percepc\w+|mudanca organizacional|poder nas organizac\w+|grupos?
Gestão de processos: process\w+ (?:de negocio|organizaciona|de trabalho|critic)\w*|mapeament\w+|\bbpm\w*\b|fluxogram\w+|cadeia de valor|melhoria de processos|gestao (?:de|por) processos
Gestão de projetos: projeto\w*|\bpmbok\b|\bpmi\b|escopo|stakeholder\w*|cronograma|\bpmo\b|caminho critico|\beap\b|scrum|ageis
Qualidade: qualidade|\bpdca\b|ishikawa|\b5w2h\b|deming|juran|pareto|kaizen|seis sigma|benchmarking|reengenharia|gespublica|iso 9
Gestão de riscos e governança: risco\w*|governanca|\bcoso\b|iso 31000|compliance|accountability|integridade|\bigg\b
Evolução da administração pública: patrimonialis\w+|burocra\w+|gerencial\w*|\bdasp\b|reforma\w* administrativa\w*|decreto-lei .{0,5}200|nova gestao publica|bresser|plano diretor da reforma
Políticas públicas: politica\w* publica\w*|agenda|formulac\w+|implementac\w+|avaliac\w+ de (?:politica|programa)\w*
Governo eletrônico e transparência: governo (?:eletronico|digital|aberto)|transparencia|acesso a informacao|participac\w+ social|ouvidoria\w*|dados abertos
Atendimento e ética: atendimento|etica|cidadao|codigo de etica
Processo decisório: decis\w+|tomada de decisao|problema\w*
Licitações e contratos: licita\w+|contrato\w*|pregao|14\.133
Marketing: marketing|mercado|cliente\w*
Administração financeira: capital de giro|fluxo de caixa|\bvpl\b|\btir\b|payback|analise de investimento|financeir\w+
''',
'Administração de Materiais':r'''
Gestão de estoques: estoque\w*|lote economico|ponto de pedido|curva abc|\babc\b|\bxyz\b|giro|ressuprimento|\bpeps\b|\bueps\b|custo medio|previsao de demanda|nivel de servico
Compras: compra\w*|fornecedor\w*|licita\w+|cotac\w+|pregao
Recebimento e armazenagem: recebiment\w+|armazen\w+|almoxarifad\w+|layout|arranjo fisico|embalage\w+|palet\w+|empilha\w+|estocage\w+|movimentac\w+
Distribuição e logística: distribuic\w+|logistic\w+|transporte\w*|modal|modais|roteiriz\w+|cadeia de suprimentos|just in time|\bjit\b
Inventário: inventari\w+|acuracia|contagem
Gestão patrimonial: patrimoni\w+|tombament\w+|bens? permanente\w*|alienac\w+|depreciac\w+|baixa|carga|desfaziment\w+|205/88
Classificação de materiais: classificac\w+|codificac\w+|especificac\w+|padronizac\w+|catalogac\w+|normalizac\w+
''',
'Contabilidade':r'''
Contabilidade pública: \bmcasp\b|setor publico|\bnbc tsp\b|\bpcasp\b|4\.320|balanco (?:orcamentario|financeiro)|variac\w+ patrimonia\w+|contabilidade publica|sistema de contas|divida ativa|restos a pagar|receita orcamentaria|despesa orcamentaria|orcamentari\w+
Contabilidade de custos: custo\w* (?:fixo|variave|direto|indireto|padrao|de producao|por absorcao|de transformacao|unitario)\w*|custeio|rateio|margem de contribuicao|ponto de equilibrio|producao equivalente|\babc\b|contabilidade de custos
Análise das demonstrações: liquidez|endividamento|rentabilidade|analise (?:vertical|horizontal|das demonstrac|de balanco)\w*|indice\w*|ciclo (?:operacional|financeiro)|prazo medio|alavancagem|capital de giro
Conceitos e patrimônio: patrimonio|equacao patrimonial|fato\w* contab\w+|estrutura conceitual|caracteristicas qualitativas|usuari\w+ da informacao|regime de competencia|principios de contabilidade|ativo|passivo
Escrituração e lançamentos: escriturac\w+|partidas dobradas|debit\w+|credit\w+|livro (?:diario|razao)|balancete|plano de contas|lancament\w+|conta\w* (?:retificadora|redutora)\w*
Balanço patrimonial: balanco patrimonial|ativo (?:circulante|nao circulante)|passivo (?:circulante|nao circulante)|patrimonio liquido|reserva\w* (?:legal|de capital|de lucro|estatutari)\w*|realizavel a longo
DRE: \bdre\b|resultado do exercicio|resultado (?:bruto|operacional)|lucro (?:bruto|liquido|operacional)|receita\w* de vendas|resultado abrangente|deducoes
DFC, DVA e DMPL: \bdfc\b|fluxos? de caixa|\bdva\b|valor adicionado|\bdmpl\b|mutac\w+ do patrimonio|notas explicativas
Estoques: estoque\w*|\bpeps\b|\bueps\b|cpc 16|\bcmv\b|custo das mercadorias|inventario
Imobilizado, intangível e redução ao valor recuperável: imobilizado|depreciac\w+|intangive\w+|amortizac\w+|valor recuperavel|impairment|exaust\w+|goodwill|cpc 0?4|cpc 27|vida util|propriedade\w* para investimento
Investimentos e consolidação: equivalencia patrimonial|coligad\w+|controlad\w+|investimento\w*|consolidac\w+|combinac\w+ de negocios|consolidad\w+|cpc 18
Provisões e passivos: provis\w+|contingent\w+|cpc 25|evento\w* subsequente\w*
Instrumentos financeiros e receitas: instrumento\w* financeiro\w*|valor justo|custo amortizado|cpc 4[78]|reconhecimento da receita|ajuste a valor presente|arrendamento
Destinação do lucro e capital social: dividendo\w*|capital social|debentur\w+|juros sobre o capital|destinac\w+ do (?:lucro|resultado)|acoes em tesouraria
Folha, tributos e retenções: folha de pagamento|encargos|\birrf\b|\biss\b|\bicms\b|retenc\w+|tribut\w+|lucro (?:real|presumido)|\bpis\b|\bcofins\b
Perícia contábil: perici\w+|perito\w*|laudo
Auditoria: auditor\w*|parecer
''',
'Auditoria e Controle':r'''
Normas e conceitos de auditoria: \bnbc ta\b|normas? de auditoria|conceito\w*|auditoria (?:interna|independente|externa)|independencia|etica|ceticismo|ipp?f\b|\biia\b|\bintosai\b|\bissai\b
Planejamento e risco de auditoria: planejament\w+|materialidade|risco\w* (?:de auditoria|de deteccao|inerente|de controle|de distorcao)|matriz de|programa de auditoria|relevancia|escopo
Testes e procedimentos: teste\w*|procediment\w+|circularizac\w+|confirmac\w+ externa|observac\w+|inspecao|tecnica\w*|recalculo|entrevista|analitic\w+
Evidências e papéis de trabalho: evidencia\w*|pape\w+ de trabalho|documentac\w+|achado\w*
Amostragem: amostra\w*
Relatório e parecer: relatori\w+|parecer|opiniao|ressalva|adversa|absten\w+|enfase
Fraude e erro: fraude\w*|erro\w*|distorc\w+
Controle interno: controle\w* interno\w*|\bcoso\b|segregac\w+|ambiente de controle|linhas? de defesa|\bcgu\b
Gestão de riscos e governança: gestao de riscos|governanca|iso 31000|apetite|integridade|compliance
Auditoria governamental: governamenta\w*|auditoria (?:operacional|de conformidade|de desempenho|do setor publico)|setor publico|\bnbasp\b|monitoramento|tomada de contas|prestac\w+ de contas
Tribunais de contas e controle externo: tribuna\w+ de contas|controle externo|\btcu\b|\btce\b|julga\w+ as contas|denuncia
''',
'Informática':r'''
Windows: windows
Linux: linux|ubuntu|debian|\bkde\b|\bgnome\b
Word e Writer: \bword\b|writer|editor\w* de texto
Excel e Calc: excel|calc\b|planilha\w*|celula\w*
PowerPoint e Impress: powerpoint|impress\b|apresentac\w+|slides?
Internet e navegadores: internet|intranet|navegador\w*|browser\w*|chrome|firefox|edge|explorer|cookies?|\burl\b|busca|google|download|paginas? web|protocolo
Correio eletrônico: e.?mail\w*|correio eletronico|outlook|thunderbird|webmail
Segurança da informação: seguranca|virus|malware\w*|phishing|ransomware|firewall|antivirus|criptograf\w+|worm\w*|trojan|cavalo de troia|backup|certificad\w+ digita\w+|assinatura digital|spyware|senha\w*
Computação em nuvem e colaboração: nuvem|cloud|onedrive|google drive|teams|dropbox|office 365|microsoft 365
Redes de computadores: rede\w*|\btcp\b|\bip\b|roteador\w*|switch\w*|wi-?fi|topologia|\blan\b|\bvpn\b
Hardware: hardware|processador\w*|memoria|\bram\b|\bcpu\b|disco|\busb\b|impressora\w*|periferic\w+|\bssd\b
Arquivos e pastas: arquivo\w*|pasta\w*|diretori\w+|extens\w+|lixeira
Banco de dados: banco\w* de dados|\bsql\b
Inteligência artificial e dados: inteligencia artificial|big data|aprendizado de maquina|chatgpt|mineracao de dados|power bi|business intelligence
''',
'Tecnologia da Informação':r'''
Banco de dados e SQL: bancos? de dados|\bsql\b|\bsgbd\b|oracle|postgres\w*|mysql|normaliza\w+|forma normal|chave (?:primaria|estrangeira)|transac\w+|\bacid\b|entidade.relacionamento|modelo (?:relacional|conceitual|logico)|\bnosql\b|mongodb|trigger\w*|stored procedure|join\b|indices?|tuplas?
Business intelligence, data warehouse e mineração: business intelligence|\bbi\b|data (?:warehouse|mart|mining|lake)|\bolap\b|\betl\b|mineracao de dados|modelagem dimensional|tabela fato|power bi|tableau
Ciência de dados e inteligência artificial: aprendizado|machine learning|deep learning|redes? neura\w+|inteligencia artificial|big data|hadoop|spark|regressao|clusteriz\w+|linguagem natural|pandas|classificador\w*|overfitting
Engenharia de requisitos: requisito\w*|caso\w* de uso|historia\w* de usuario|prototip\w+|elicitac\w+
Engenharia de software e UML: engenharia de software|\buml\b|diagrama\w* de|ciclo de vida|modelo (?:cascata|espiral|incremental|em v)|\brup\b|processo unificado|\bcmmi\b|\bmps\b|pontos? de funcao|\bapf\b|metrica\w*
Métodos ágeis: age\w+|scrum|kanban|\bxp\b|extreme programming|sprint\w*|product owner|backlog|\bsafe\b
Testes de software: teste\w* (?:de|unitario|automatiz|funciona|caixa)\w*|caixa.(?:preta|branca)|\btdd\b|\bbdd\b|selenium|junit
Arquitetura e padrões de projeto: padr\w+ de projeto|design pattern\w*|\bmvc\b|microsservic\w+|microservic\w+|arquitetura (?:de software|em camadas|orientada|hexagonal)|\bsoa\b|web services?|\brest\b|\bsoap\b|\bapis?\b|solid\b|singleton|acoplamento|ddd\b
Programação: java\b|python|javascript|\bphp\b|c#|\.net|kotlin|swift|orientac\w+ a objetos|heranca|polimorfismo|encapsulamento|classe\w*|metodo\w*|\blinguage\w+ de programacao|compilador\w*|spring|hibernate|\bjpa\b|servlet\w*|algoritmo\w*|variave\w+|recurs(?:ao|iv)\w*
Estruturas de dados: estruturas? de dados|lista\w* (?:encadead|ligad)\w*|pilha\w*|fila\w*|arvore\w*|grafo\w*|ordenac\w+|\bhash\b|vetor\w*|complexidade
Desenvolvimento web e móvel: html\w*|\bcss\w*|react\w*|angular|\bvue\b|front.?end|responsiv\w+|mobile|android|\bios\b|\bajax\b|\bjson\b|\bxml\b|\bdom\b|acessibilidade|e-?mag|usabilidade
DevOps, contêineres e nuvem: devops|docker|kubernetes|cont[ae]iner\w*|\bci\/cd\b|integracao continua|jenkins|\bgit\b|versionamento|ansible|terraform|nuvem|cloud|\baws\b|azure|\biaas\b|\bpaas\b|\bsaas\b
Redes de computadores: rede\w* (?:de computadores|local|sem fio)|\btcp\b|\budp\b|\bip\b|ipv[46]|\bosi\b|roteador\w*|roteament\w+|switch\w*|\bvlan\w*|\bbgp\b|\bospf\b|\brip\b|ethernet|\bdns\b|\bdhcp\b|\bhttps?\b|\bsmtp\b|\bsnmp\b|\bmpls\b|\bqos\b|wi-?fi|802\.\d|\bvoip\b|sub-?rede\w*|protocolo\w*|\bnat\b|cabeament\w+|fibra
Segurança da informação: seguranca|criptograf\w+|firewall\w*|\bids\b|\bips\b|\bvpn\b|ataque\w*|malware\w*|virus|\bddos\b|\bdos\b|certificad\w+ digita\w+|assinatura digital|\bpki\b|27001|27002|autenticac\w+|vulnerabilidade\w*|\bowasp\b|sql injection|\bxss\b|phishing|\blgpd\b|\bipsec\b|\btls\b|\bssl\b|\bsiem\b|pentest|confidencialidade|incidente\w* de seguranca|\brsa\b|\baes\b
Sistemas operacionais: sistemas? operaciona\w+|linux|windows|\bunix\b|kernel|shell|bash|active directory|escalonament\w+|deadlock|memoria virtual|pagina\w+|threads?|\bred hat\b|powershell
Servidores, armazenamento e virtualização: virtualiz\w+|hipervisor\w*|hypervisor|vmware|storage|\braid\b|\bsan\b|\bnas\b|backup\w*|alta disponibilidade|cluster\w*|datacenter|data center|servidor\w* (?:de aplicac|web)\w*|tomcat|jboss|apache|nginx|balanceament\w+
Arquitetura de computadores: processador\w*|\bcpu\b|memoria\w* (?:cache|ram|principal)|barrament\w+|\brisc\b|\bcisc\b|registrador\w*|pipeline|arquitetura de computadores|bin[aá]ri\w+|hexadecima\w+
Governança e gestão de TI: governanca|\bcobit\b|\bitil\b|gerenciamento de servico\w*|\bpdti\w*|\bpeti\b|catalogo de servico\w*|\bsla\b|acordo\w* de nivel|central de servico|gestao de (?:mudanca|incidente|problema)\w*|togaf|20000
Gestão de projetos: \bpmbok\b|\bpmi\b|gerenciamento de projeto\w*|escopo|cronograma|termo de abertura|\beap\b|\bpmo\b
Processos de negócio: \bbpmn?\b|processo\w* de negocio|modelagem de processo\w*
Contratações de TI: contratac\w+|in(?:strucao)? (?:normativa )?.{0,12}(?:01|1|4|04|94)\/20|fiscal\w*|14\.133|licita\w+
Continuidade de negócios e riscos: continuidade|22301|recuperac\w+ de desastre|gestao de riscos|27005|plano de contingencia
Gestão eletrônica de documentos e portais: portais?|gestao (?:eletronica|de conteudo)|\bged\b|\becm\b|\bcms\b|wiki
''',
'Medicina':r'''
Cardiologia: cardi\w+|miocard\w+|infarto|coronari\w+|angina|arritmi\w+|fibrilac\w+ atrial|hipertens\w+ arterial|insuficiencia cardiaca|eletrocardiogram\w+|\becg\b|valv\w+|aort\w+|endocardite|pericard\w+
Pneumologia: pulmon\w+|pneumoni\w+|asma|\bdpoc\b|tuberculose|bronqui\w+|derrame pleural|pleura\w*|respiratori\w+|espirometria|pneumotorax|apneia
Gastroenterologia e hepatologia: gastr\w+|hepat\w+|cirrose|ulcera peptica|esofag\w+|pancrea\w+|intestin\w+|diarreia|crohn|colite|refluxo|colangite|colecist\w+|helicobacter|ascite|hemorragia digestiva
Nefrologia: ren(?:al|ais)|nefr\w+|dialise|glomerul\w+|creatinina|hiponatremia|hipercalemia|hiperpotassemia|acido.base|acidose
Endocrinologia: diabet\w+|insulin\w+|tireoid\w+|tireo\w+|cushing|addison|adrenal|suprarrena\w+|hipofis\w+|obesidade|cetoacidose|osteoporose|hiperparatireo\w+|glicemia|dislipidemia
Neurologia: neurolog\w+|cefale\w+|enxaqueca|epilep\w+|convuls\w+|acidente vascular|\bavc\b|parkinson|alzheimer|demencia|esclerose|meningite|miasten\w+|neuropat\w+|guillain|encefal\w+
Psiquiatria: psiquiatr\w+|depress\w+|esquizofren\w+|bipolar|ansiedade|panico|psicotic\w+|antidepressiv\w+|litio|transtorno\w*|delirium|alcoolism\w+|abstinencia|antipsicotic\w+
Infectologia: infecc\w+|\bhiv\b|\baids\b|dengue|malaria|sifilis|sepse|septic\w+|antibiotic\w+|leishmaniose|hanseniase|covid|influenza|chagas|leptospirose|toxoplasm\w+|tetano|zika|febre amarela|parasit\w+|fung\w+
Reumatologia: reumat\w+|lupus|artrite|gota|fibromialgia|vasculite\w*|esclerodermia|espondil\w+|sjogren|artrose|osteoartr\w+
Hematologia: anemi\w+|leucemi\w+|linfoma\w*|plaquet\w+|hemofilia|mieloma|coagul\w+|transfus\w+|hemoglobin\w+|falciforme|trombofilia|hemacia\w*|trombocitop\w+
Oncologia: cancer|neoplasi\w+|tumor\w*|quimioterap\w+|metasta\w+|carcinoma\w*|radioterap\w+|melanoma|estadiament\w+|oncolog\w+
Dermatologia: dermat\w+|psoriase|pele|melasma|pênfigo|penfigo|urticaria|eczema|acne|lesao cutanea|cutane\w+|alopecia
Pediatria: pediatr\w+|lactente\w*|recem.nascid\w+|neonat\w+|crianca\w*|aleitament\w+|puericultura|bronquiolite|pre-?termo|prematur\w+|escolar|adolescente
Ginecologia e obstetrícia: gesta\w+|gravid\w+|obstetr\w+|pre-?eclampsia|eclampsia|parto|puerper\w+|placent\w+|ginecolog\w+|uter\w+|ovari\w+|menstrua\w+|contracep\w+|vagin\w+|endometri\w+|climaterio|menopausa|mama\w*|abort\w+|feto|fetal
Cirurgia geral: cirurg\w+|apendic\w+|hernia\w*|abdome agudo|laparo\w+|pos-?operatori\w+|colelit\w+|obstruc\w+ intestinal|cicatrizac\w+|sutura\w*|perioperatori\w+
Trauma e urgência: trauma\w*|politrauma\w+|\batls\b|choque|parada cardiorrespiratoria|reanimac\w+|\bacls\b|queimad\w+|intoxicac\w+|emergenc\w+|glasgow|hemorragi\w+
Terapia intensiva: ventilac\w+ mecanica|terapia intensiva|\buti\b|sedac\w+|vasopressor\w*|\bsdra\b|noradrenalina|\bpeep\b|morte encefalica
Anestesiologia: anestes\w+|bloqueador\w* neuromuscular\w*|raquianestesia|peridural|propofol|intubac\w+|via aerea|opioide\w*
Ortopedia e traumatologia: fratura\w*|ortoped\w+|luxac\w+|ligament\w+|menisco\w*|coluna|quadril|joelho|ombro|tornozelo|osteomielite|escoliose|tendin\w+
Urologia: prosta\w+|urolog\w+|litiase|calculo renal|bexiga|testicul\w+|\bpsa\b|incontinencia urinaria|ureter\w*|disfuncao eretil
Oftalmologia: ocular|olhos?|glaucoma|catarata|retin\w+|cornea\w*|conjuntiv\w+|uveite|oftalm\w+|visual|estrabismo
Otorrinolaringologia: otite|ouvido|laring\w+|nasal|sinusite|rinossinusite|rinite|tonsil\w+|vertigem|surdez|otosclerose|epistaxe
Cirurgia vascular: trombose venosa|varizes|isquemia|arterial periferica|aneurisma\w*|tromboembol\w+|claudicac\w+|venos[oa] cronic\w+
Neurocirurgia: hipertensao intracraniana|hematoma (?:subdural|extradural|epidural)|hidrocefalia|traumatismo cranioencefalico|\btce\b
Radiologia e diagnóstico por imagem: tomograf\w+|ressonancia|radiograf\w+|ultrasso\w+|ecograf\w+|contraste|radiolog\w+|mamograf\w+|bi-?rads
Geriatria: idos[oa]\w*|geriatr\w+|envelhecimento|sarcopenia|fragilidade|quedas
Medicina do trabalho: trabalho|trabalhador\w*|ocupaciona\w+|ler\/dort|\bpcmso\b|\bnr-?\d+|\basos?\b|perda auditiva induzida|silicose
Medicina preventiva e saúde da família: atencao (?:primaria|basica)|epidemiolog\w+|\bsus\b|rastreament\w+|vacin\w+|prevenc\w+|saude da familia|notificac\w+ compulsoria|incidencia|prevalencia
Ética médica e perícia: codigo de etica|\bcfm\b|sigilo medico|atestado\w*|declarac\w+ de obito|perici\w+|perito|prontuario|incapacidade
Nutrologia e cuidados paliativos: cuidados paliativos|nutric\w+ (?:parenteral|enteral)|desnutric\w+|\bdor\b
Farmacologia: farmac\w+|efeito\w* (?:colatera|advers)\w*|dose|interac\w+ medicamentos\w*
''',
'Enfermagem':r'''
Ética e legislação profissional: codigo de etica|\bcofen\b|\bcoren\b|7\.498|exercicio profissional|94\.406|privativ\w+ do enfermeiro
Processo e sistematização da enfermagem: processo de enfermagem|sistematizac\w+|\bsae\b|diagnostic\w+ de enfermagem|\bnanda\b|\bnic\b|\bnoc\b|teoria\w* de enfermagem|wanda horta|\borem\b
Administração de medicamentos e cálculo: medicament\w+|medicac\w+|dose|gotejamento|gotas|via (?:intramuscular|subcutanea|intradermica|endovenosa|intravenosa)|dilu\w+|insulin\w+|soro
Sinais vitais e exame físico: sinais vitais|pressao arterial|frequencia (?:cardiaca|respiratoria)|temperatura|exame fisico|ausculta|palpac\w+|percuss\w+
Procedimentos e fundamentos: sonda\w*|cateter\w*|curativo\w*|punc\w+|oxigenoterapia|aspirac\w+|banho|lavagem|higiene|drenos?|enema
Feridas: ferida\w*|lesao por pressao|lesoes por pressao|ulcera\w*|cicatrizac\w+|cobertura\w*|desbridament\w+|estomi\w+
Biossegurança, infecção e esterilização: biosseguranc\w+|infecc\w+ (?:hospitalar|relacionad)\w*|esteriliz\w+|desinfec\w+|higienizac\w+ das maos|precauc\w+|\bepis?\b|\bcme\b|autoclave|\bccih\b|residuos
Saúde da mulher: gesta\w+|pre-?natal|parto|puerper\w+|aleitament\w+|mama|colo d[eo] uter\w+|ginecolog\w+|obstetr\w+|papanicolau
Saúde da criança e do adolescente: crianca\w*|recem.nascid\w+|lactente\w*|neonat\w+|pediatr\w+|puericultura|adolescente
Imunização: vacin\w+|imuniz\w+|rede de frio|\bbcg\b|calendario
Saúde do adulto e doenças crônicas: hipertens\w+|diabet\w+|cardiac\w+|\bdpoc\b|renal|dialise|insuficiencia|cronic\w+
Saúde do idoso: idos[oa]\w*
Saúde mental: saude mental|psiquiatr\w+|\bcaps\b|transtorno\w*|depress\w+|suicid\w+|esquizofren\w+|psicossocial
Urgência e emergência: urgenc\w+|emergenc\w+|parada cardiorrespiratoria|reanimac\w+|trauma\w*|choque|queimad\w+|\bsamu\b|classificac\w+ de risco|manchester|convuls\w+
Terapia intensiva: \buti\b|terapia intensiva|ventilac\w+ mecanica|monitorizac\w+|\bpvc\b|glasgow
Centro cirúrgico: cirurg\w+|perioperatori\w+|pre-?operatori\w+|pos-?operatori\w+|anestes\w+|recuperac\w+ pos
Doenças transmissíveis: tuberculose|hanseniase|\bhiv\b|sifilis|dengue|hepatite|\bist\b|covid|meningite|transmissi\w+
Saúde pública e atenção básica: \bsus\b|8\.080|8\.142|atencao (?:basica|primaria)|saude da familia|\besf\b|epidemiolog\w+|vigilancia|notificac\w+
Gestão e segurança do paciente: seguranca do paciente|gerenciament\w+|dimensionament\w+|liderang\w+|lideranca|escala|supervis\w+|auditoria|evento\w* adverso\w*
Enfermagem do trabalho: saude do trabalhador|acidente\w* de trabalho|\bnr-?\d+|ocupaciona\w+
Oncologia: cancer|quimioterap\w+|oncolog\w+|neoplas\w+|extravasament\w+
''',
'Odontologia':r'''
Dentística e materiais dentários: resina\w*|amalgama|restaurac\w+|dentistica|adesiv\w+|ionomero|cimento\w*|preparo cavitario|clareament\w+|esmalte|dentina|materia\w+ (?:dentari|restaurador)\w*
Endodontia: endodon\w+|canal radicular|canais radiculares|polp\w+|pulp\w+|periapic\w+|obturac\w+|hipoclorito
Periodontia: periodon\w+|gengiv\w+|raspagem|calculo dental|bolsa\w* periodonta\w+|biofilme
Cirurgia bucomaxilofacial: exodont\w+|cirurg\w+|terceiro\w* molar\w*|bucomaxil\w+|fratura\w*|alveol\w+|mandibul\w+|implante\w*
Prótese: protese\w*|coroa\w*|moldagem|oclus\w+|arco facial|nucleo|desdentad\w+
Ortodontia: ortodon\w+|malocluss?\w+|angle|bracket\w*|cefalometr\w+
Odontopediatria: odontopediatr\w+|deciduo\w*|crianca\w*|erupc\w+|selante\w*
Cariologia e prevenção: carie\w*|fluor\w*|prevenc\w+|escovac\w+|cariogenic\w+
Estomatologia e patologia bucal: estomatolog\w+|leucoplasia|cisto\w*|lesao|lesoes|carcinoma|mucosa|candid\w+|ameloblastoma|afta\w*|herpes
Radiologia: radiogra\w+|radiolog\w+|panoramica|raios? x|tomograf\w+
Anestesiologia e terapêutica: anestes\w+|lidocaina|vasoconstritor\w*|analgesic\w+|antibiotic\w+|anti-?inflamatori\w+|profilaxia
Biossegurança: biosseguranc\w+|esteriliz\w+|autoclave|\bepi\b|desinfec\w+
Saúde bucal coletiva: saude bucal|\bsus\b|\bcpo-?d\b|epidemiolog\w+|brasil sorridente|coletiva|atencao basica
Pacientes especiais e sistêmicos: diabet\w+|hipertens\w+|gesta\w+|necessidades especiais|cardiopat\w+|sistemic\w+|\bhiv\b
Ética e odontologia legal: codigo de etica|\bcfo\b|odontologia legal|prontuario|perici\w+|identificac\w+ humana
Disfunção temporomandibular: temporomandibul\w+|\batm\b|\bdtm\b|bruxismo
''',
'Farmácia':r'''
Farmacologia: farmacocinetic\w+|farmacodinam\w+|receptor\w*|agonista\w*|antagonista\w*|mecanismo de acao|biodisponibilidade|meia-?vida|anti-?hipertensiv\w+|antibiotic\w+|anti-?inflamatori\w+|efeito\w* adverso\w*|interac\w+
Assistência farmacêutica: assistencia farmaceutica|\brename\b|selec\w+ de medicament\w+|programac\w+|componente (?:basico|especializado|estrategico)|\bsus\b|uso racional|farmacoeconomia
Farmácia hospitalar: hospitalar\w*|dose unitaria|\bcft\b|comissao de farmacia|padronizac\w+|nutricao parenteral|quimioterap\w+
Atenção e clínica farmacêutica: atencao farmaceutica|farmaceutico clinico|farmacovigilanc\w+|adesao|seguimento|\bprm\b
Legislação farmacêutica: portaria|344|\brdc\b|5\.991|13\.021|\banvisa\b|controle especial|psicotropic\w+|receit\w+|codigo de etica
Farmacotécnica e tecnologia: farmacotecnic\w+|comprimido\w*|capsula\w*|emuls\w+|suspens\w+|excipiente\w*|manipulac\w+|pomada\w*|dissoluc\w+
Análises clínicas: hemogram\w+|hematolog\w+|bioquimic\w+|urina|microbiolog\w+|cultura|parasitolog\w+|imunolog\w+|sorolog\w+|coleta
Controle de qualidade e química: controle de qualidade|cromatograf\w+|\bhplc\b|espectrofot\w+|farmacopeia|titulac\w+|validac\w+|estabilidade
Toxicologia: toxic\w+|intoxicac\w+|veneno\w*|antidoto\w*
Armazenamento e logística: armazen\w+|estoque\w*|distribuic\w+|dispensac\w+
''',
'Psicologia':r'''
Avaliação psicológica e psicodiagnóstico: avaliac\w+ psicologica|psicodiagnostic\w+|teste\w*|laudo|entrevista|\bsatepsi\b|instrument\w+ psicolog\w+|psicometr\w+|projetiv\w+
Psicopatologia: psicopatolog\w+|transtorno\w*|\bdsm\b|\bcid\b|esquizofren\w+|depress\w+|ansiedade|psicose\w*|delirio\w*|bipolar|autis\w+
Teorias da personalidade e psicanálise: psicanali\w+|freud\w*|lacan\w*|winnicott|melanie klein|inconsciente|ego\b|transferencia|personalidade|jung\w*|edipo|mecanismo\w* de defesa
Terapias cognitivo-comportamentais: cognitiv\w+|behavioris\w+|skinner|comportamental|reforc\w+|condicionament\w+|\btcc\b|crencas
Humanismo, Gestalt e fenomenologia: rogers|gestalt\w*|humanis\w+|fenomenolog\w+|existencial\w*
Desenvolvimento e aprendizagem: desenvolvimento (?:humano|infantil|cognitivo|psicologico)|piaget|vygotsky|wallon|aprendizagem|infancia|adolescen\w+|envelheciment\w+
Psicologia escolar: escola\w*|educaciona\w+|dificuldade\w* de aprendizagem|fracasso escolar
Psicologia organizacional e do trabalho: organizaciona\w+|trabalho|recrutament\w+|selecao|treinament\w+|clima|burnout|lideranca|motivac\w+|avaliacao de desempenho|equipe\w*
Psicologia social e comunitária: psicologia social|grupo\w*|comunitari\w+|representac\w+ socia\w+|preconceito|identidade|estereotipo\w*
Psicologia da saúde e hospitalar: hospita\w+|saude|cuidados paliativos|equipe multi\w+|interconsulta|luto
Saúde mental e reforma psiquiátrica: saude mental|reforma psiquiatrica|\bcaps\b|10\.216|psicossocial|drogas|alcool|suicid\w+
Psicologia jurídica: jurid\w+|perici\w+|alienac\w+ parental|guarda|adoc\w+|socioeducativ\w+|depoimento|prisiona\w+|violencia
Ética profissional: etica|\bcfp\b|sigilo|conselho federal|documento\w* (?:escrit|psicolog)\w*
Família e grupos: familia\w*|sistemic\w+|casal
Neuropsicologia e processos básicos: neuropsic\w+|memoria|atencao|percepc\w+|emoc\w+|funcoes executivas|cerebr\w+|linguagem
''',
'Serviço Social':r'''
Fundamentos históricos e teóricos: reconceituac\w+|historic\w+|genese|marx\w*|positivis\w+|fenomenolog\w+|conservador\w*|questao social|capital\w*|neoliberal\w*
Ética e regulamentação profissional: codigo de etica|8\.662|etic\w+|\bcfess\b|projeto etico|atribuic\w+ privativ\w+|competencia\w* profission\w+|sigilo
Instrumentos e técnicas: instrument\w+|visita\w* domiciliar\w*|entrevista|laudo\w*|parecer\w* socia\w+|estudo social|perici\w+|relatorio\w*|estudo socioeconomico
Política de assistência social: assistencia social|\bsuas\b|\bloas\b|8\.742|\bcras\b|\bcreas\b|\bbpc\b|\bpnas\b|bolsa familia|cadastro unico|protecao social
Seguridade, previdência e saúde: seguridade|previdencia|\bsus\b|saude|reforma (?:sanitaria|psiquiatrica)|8\.080
Políticas sociais e controle social: politica\w* socia\w+|politica\w* publica\w*|conselho\w*|controle social|participac\w+|financiament\w+|estado de bem.estar
Família, criança e adolescente: familia\w*|crianca\w*|adolescente\w*|\beca\b|8\.069|adoc\w+|acolhiment\w+|socioeducativ\w+
Pessoa idosa e com deficiência: idos[oa]\w*|deficien\w+
Mulheres, gênero e raça: mulher\w*|genero|violencia domestica|racia\w+|racismo|lgbt\w*
Planejamento e gestão social: planejament\w+|gestao|projeto\w* socia\w+|avaliac\w+|monitorament\w+|indicador\w*
Pesquisa social: pesquisa|metodo\w*|qualitativ\w+|quantitativ\w+
Trabalho e organizações: trabalho|trabalhador\w*|empresa\w*|recursos humanos|saude do trabalhador
''',
'Conhecimentos Pedagógicos':r'''
LDB e legislação educacional: \bldb\b|9\.394|diretrizes e bases|constituic\w+|plano nacional de educacao|\bpne\b|13\.005|fundeb|legislac\w+|\bcne\b
BNCC e currículo: \bbncc\b|base nacional comum|curricul\w+|diretrizes curriculares|interdisciplin\w+|transversa\w+
Tendências e teorias pedagógicas: tendencia\w*|libaneo|saviani|paulo freire|escola nova|tradicional|tecnicis\w+|libertador\w*|critico.social|dewey|pedagogia
Teorias da aprendizagem e desenvolvimento: piaget|vygotsk\w+|wallon|ausubel|zona de desenvolvimento|construtivis\w+|sociointeracion\w+|behavioris\w+|desenvolvimento (?:infantil|cognitivo|humano)|aprendizagem significativa|estagio
Didática e planejamento: didatic\w+|planejament\w+|plano de (?:aula|ensino)|objetivo\w* de (?:ensino|aprendizagem)|metodolog\w+|metodos? de ensino|sequencia\w* didatica\w*|projeto\w* (?:de trabalho|didatic)\w*
Avaliação da aprendizagem: avaliac\w+|formativ\w+|somativ\w+|diagnostica|luckesi|hoffmann|\bsaeb\b|\bideb\b|recuperac\w+
Projeto político-pedagógico e gestão escolar: projeto (?:politico|pedagogic)\w*|\bppp\b|gestao (?:escolar|democratica)|conselho\w* escolar\w*|coordenac\w+ pedagogica|direc\w+ escolar|autonomia
Educação inclusiva: inclu\w+|deficien\w+|educacao especial|\baee\b|libras|autis\w+|acessibilidade|altas habilidades|braille
Educação infantil: educacao infantil|brincar|brincadeira\w*|creche|crianca\w* pequena\w*|ludic\w+|bebe\w*
Alfabetização e letramento: alfabetiz\w+|letrament\w+|ferreiro|leitura|escrita|psicogenese
Educação de jovens e adultos: jovens e adultos|\beja\b
Diversidade, raça e gênero: diversidade|10\.639|11\.645|etnico\w*|racia\w+|genero|indigena\w*|quilombola|campo|direitos humanos
Tecnologias na educação: tecnologia\w*|digita\w+|\btics?\b|\btdics?\b|ensino hibrido|a distancia|\bead\b|metodologias ativas
Relação professor, aluno e família: relac\w+ (?:professor|entre)|familia\w*|disciplina|indisciplina|bullying|mediac\w+|formacao (?:docente|continuada|de professores)|professor reflexivo
''',
'Arquivologia':r'''
Conceitos e princípios: principio\w*|proveniencia|organicidade|unicidade|respeito aos fundos|conceito\w*|fundo\w*|teoria
Gestão de documentos: gestao (?:de|documental)|protocolo\w*|tramit\w+|autuac\w+|expedic\w+|producao|correspondencia\w*
Ciclo vital e três idades: tres idades|arquivo\w* (?:corrente|intermediario|permanente)\w*|valor (?:primario|secundario)|idade
Classificação e código: classificac\w+|codigo de classificac\w+|plano de classificacao
Avaliação e tabela de temporalidade: temporalidade|avaliac\w+|eliminac\w+|destinac\w+|prazo\w* de guarda|transferencia|recolhiment\w+
Arquivamento e ordenação: arquivament\w+|ordenac\w+|metodo\w* (?:alfabetic|numeric|geografic|ideografic|duplex|digito)\w*|alfabetac\w+|alfabetic\w+
Descrição e instrumentos de pesquisa: descric\w+|\bisad\b|\bnobrade\b|inventario\w*|instrumento\w* de pesquisa|\bguia\b|catalogo|arranjo
Preservação e conservação: preservac\w+|conservac\w+|restaurac\w+|umidade|temperatura|acondicionament\w+|higienizac\w+
Documentos digitais e microfilmagem: digita\w+|eletronic\w+|microfilm\w+|\bsigad\b|e-?arq|metadados|\bicp\b|assinatura
Legislação arquivística: 8\.159|\bconarq\b|decreto|legislac\w+|acesso|sigilo\w*|12\.527
Tipologia e diplomática: tipolog\w+|diplomatic\w+|especie\w*|genero|suporte|formato|ostensiv\w+
''',
'Saúde Pública':r'''
SUS: princípios e legislação: \bsus\b|8\.080|8\.142|integralidade|universalidade|equidade|descentralizac\w+|7\.508|regionalizac\w+
Atenção básica e saúde da família: atencao (?:basica|primaria)|saude da familia|\besf\b|\bpnab\b|agente\w* comunitari\w+|\bnasf\b|territori\w+|visita domiciliar
Epidemiologia e indicadores: epidemiolog\w+|incidencia|prevalencia|mortalidade|letalidade|indicador\w*|surto|epidemia|endemia|estudo\w* (?:de coorte|caso|transversa)\w*|risco relativo
Vigilância em saúde: vigilanc\w+|notificac\w+|sanitari\w+|\banvisa\b|investigac\w+
Doenças transmissíveis e endemias: dengue|aedes|malaria|chagas|leishmaniose|raiva|tuberculose|hanseniase|vetor\w*|leptospirose|zika|chikungunya|esquistossomose|covid|\bhiv\b
Imunização: vacin\w+|imuniz\w+
Controle e participação social: controle social|conselho\w* de saude|conferencia\w* de saude|participac\w+
Financiamento e gestão: financiament\w+|gestao|fundo\w* de saude|pacto|planejament\w+|regulac\w+|141/2012
Promoção da saúde: promoc\w+ da saude|determinantes|educac\w+ em saude|humanizac\w+|intersetorial\w*
Redes de atenção: rede\w* de atencao|urgenc\w+|rede cegonha|psicossocial|\bcaps\b
Saúde do trabalhador: trabalhador\w*|\bcerest\b|\bnr\b
''',
'Língua Portuguesa':r'''
Interpretação de texto: texto|ideias?|infere|depreende|autor\b
Pontuação: virgula\w*|pontuac\w+|dois-?pontos|travess\w+|ponto e virgula
Concordância: concordancia|plural|singular
Regência e crase: crase|regencia|preposic\w+
Classes de palavras: pronome\w*|adverbi\w+|conjunc\w+|substantiv\w+|adjetiv\w+|artigo definido|verb\w+
Sintaxe: sujeito|objeto (?:direto|indireto)|orac\w+|period\w+|predicat\w+|sintatic\w+
Semântica e reescrita: sentido\w*|sinonim\w+|reescri\w+|substitu\w+|significad\w+
Ortografia e acentuação: acentuac\w+|ortograf\w+|hifen|acento
Redação oficial: redacao oficial|oficio|memorando|manual de redacao|vocativo|correspondencia\w* oficia\w+|expediente\w*
Linguística e literatura: linguistic\w+|literatura|literari\w+|fonema\w*|genero\w* textua\w+
''',
'Raciocínio Lógico':r'''
Proposições e conectivos: proposic\w+|conectivo\w*|tabela.verdade|condicional|disjunc\w+|negac\w+|equivalen\w+|tautologia
Argumentação: argument\w+|premissa\w*|conclus\w+|silogism\w+
Contagem e probabilidade: probabilidade|combinac\w+|permutac\w+|anagrama\w*|maneiras distintas|quantidade de maneiras
Conjuntos: conjunto\w*|diagrama
Sequências e problemas: sequencia\w*|sucess\w+
''',
'Matemática':r'''
Porcentagem, razão e proporção: porcent\w+|percentua\w+|raz\w+ |proporc\w+|regra de tres|%
Funções e equações: func\w+|equac\w+|grafico|raiz|polinomi\w+
Geometria: area|triangul\w+|retangul\w+|circul\w+|volume|geometr\w+|cilindr\w+|angulo\w*
Progressões e sequências: progress\w+|sequencia
Matemática financeira: juros|capital|montante|taxa|desconto|amortizac\w+
Contagem, probabilidade e estatística: probabilidade|combinac\w+|media|mediana|desvio
Matrizes e sistemas: matriz\w*|determinante|sistema\w* linear\w*
''',
'Estatística':r'''
Estatística descritiva: media|mediana|moda|desvio.padrao|variancia amostral|quarti\w+|histogram\w+|box-?plot|assimetria|curtose|coeficiente de variacao
Probabilidade: probabilidade|bayes|evento\w*|independent\w+|condicional
Distribuições de probabilidade: distribuic\w+|binomial|poisson|normal|exponencial|gama|variave\w+ aleatori\w+|funcao de densidade|esperanca
Amostragem: amostrage\w+|aleatoria simples|estratificad\w+|conglomerado\w*|tamanho da amostra|populac\w+ finita
Inferência e estimação: estimador\w*|verossimilhanca|intervalo\w* de confianca|vies|viesad\w+|suficient\w+|consistente|erro quadratico
Testes de hipóteses: hipotese\w*|p-?valor|nivel descritivo|significancia|poder do teste|qui-?quadrado|t de student|nao parametric\w+
Regressão e correlação: regress\w+|correlac\w+|minimos quadrados|residuo\w*|coeficiente de determinacao|anova|modelos? linear\w*
Séries temporais: serie\w* tempora\w+|arima|autorregressiv\w+|estacionari\w+|media\w* move\w+
Análise multivariada e de dados: multivariada|componentes principais|analise fatorial|cluster\w*|agrupament\w+|discriminante
Processos estocásticos: markov|estocastic\w+|fila\w*
Planejamento de experimentos e controle de qualidade: experiment\w+|delineament\w+|fatorial|controle estatistico|grafico\w* de controle
''',
'Economia':r'''
Microeconomia: demanda|oferta|elasticidade|utilidade|consumidor|preferencia\w*|curva\w* de indiferenca|custo marginal|producao|firma\w*
Estruturas de mercado: monopoli\w+|oligopoli\w+|concorrencia (?:perfeita|monopolistica)|cartel|cournot|teoria dos jogos|nash|poder de mercado
Falhas de mercado e setor público: externalidade\w*|bens publicos|assimetria|selecao adversa|risco moral|falha\w* de mercado|tribut\w+|setor publico|regulac\w+
Contas nacionais: \bpib\b|contas nacionais|produto (?:interno|nacional)|renda nacional|deflator
Política monetária e moeda: monetari\w+|moeda|banco central|taxa de juros|base monetaria|redesconto|compulsori\w+|inflac\w+
Política fiscal: fiscal|divida publica|deficit|superavit|gasto\w* (?:public|do governo)\w*
Economia internacional: cambi\w+|balanco de pagamentos|comercio internacional|exportac\w+|importac\w+|vantage\w+ comparativ\w+|mundell
Modelos macroeconômicos e crescimento: is-?lm|keynes\w*|multiplicador|oferta agregada|demanda agregada|phillips|crescimento|solow|desempreg\w+
Economia brasileira: economia brasileira|plano real|plano cruzado|substituic\w+ de importac\w+|milagre economico|collor|\bpnd\b|plano de metas
Desenvolvimento e desigualdade: desenvolvimento|desigualdade|\bgini\b|\bidh\b|pobreza|regiona\w+
Engenharia econômica e finanças: \bvpl\b|valor presente|taxa interna|investimento\w*|juros compostos|fluxo de caixa
''',
'Engenharia Civil':r'''
Concreto e estruturas: concreto|armadura\w*|viga\w*|pilar\w*|laje\w*|protendid\w+|estrutura\w*|6118|cisalhament\w+|flexao|aco\b|estruturas? metalica\w*
Análise estrutural e resistência dos materiais: momento fletor|esforco\w*|isostatic\w+|hiperestatic\w+|tens\w+|deformac\w+|modulo de elasticidade|flambagem|trelica\w*
Geotecnia e fundações: solo\w*|fundac\w+|sapata\w*|estaca\w*|recalque\w*|\bspt\b|sondagem|talud\w+|adensament\w+|compactac\w+|granulometr\w+|muro\w* de arrimo|tubul\w+
Materiais de construção: cimento\w*|agregado\w*|argamassa\w*|aditivo\w*|material|materiais|cal\b|ceramic\w+|madeira\w*
Construção e patologia das edificações: alvenaria|revestiment\w+|impermeabiliz\w+|formas?|telhado\w*|cobertura|fissura\w*|patolog\w+|trinca\w*|esquadria\w*|pintura|canteiro
Orçamento, planejamento e gestão de obras: orcament\w+|\bbdi\b|\bsinapi\b|\bsicro\b|composic\w+ de custo\w*|cronograma|\bpert\b|\bcpm\b|curva s|planejament\w+|medic\w+|caminho critico
Fiscalização, licitação e contratos: fiscaliz\w+|licita\w+|contrato\w*|diario de obra|projeto basico|14\.133|8\.666|recebimento
Hidráulica e hidrologia: hidraulic\w+|vaza\w+|escoament\w+|hidrolog\w+|bacia\w*|perda de carga|bomba\w*|canal|canais|barrage\w+|precipitac\w+
Saneamento: esgoto\w*|saneament\w+|tratamento de agua|\beta\b|\bete\b|residuos|drenagem|abasteciment\w+|aterro
Instalações prediais: instalac\w+|agua fria|agua quente|predia\w+|incendio|eletric\w+|caixa d.agua|reservatori\w+
Estradas e pavimentação: paviment\w+|asfal\w+|rodov\w+|estrada\w*|terraplen\w+|\bcbr\b|subleito|trafego|ferrov\w+|betuminos\w+
Topografia: topograf\w+|nivelament\w+|curvas de nivel|teodolito|levantament\w+|azimute
Avaliação e perícia: avaliac\w+ de imove\w+|14653|perici\w+|laudo|vistoria|depreciac\w+
Segurança do trabalho: seguranca|\bnr-?\s?\d+|\bepi\b
Projetos e BIM: \bbim\b|autocad|planta\w* baixa\w*|desenho tecnico|escala|projeto arquitetonico
''',
'Arquitetura e Urbanismo':r'''
Projeto arquitetônico e desenho: projeto\w*|desenho|planta|\bbim\b|autocad|escala|representac\w+|programa de necessidades|partido
Urbanismo e planejamento urbano: urban\w+|plano diretor|zoneament\w+|10\.257|estatuto da cidade|loteament\w+|6\.766|cidade\w*|coeficiente de aproveitamento|mobilidade
Patrimônio histórico: patrimonio|tombament\w+|restauro|restaurac\w+|\biphan\b|preservac\w+|carta de (?:veneza|atenas)
História da arquitetura: barroc\w+|moderni\w+|le corbusier|niemeyer|goti\w+|renascen\w+|historia|ecletism\w+|neoclassic\w+
Conforto ambiental: conforto|ventilac\w+|iluminac\w+|acustic\w+|insolac\w+|brise\w*|termic\w+|bioclimatic\w+|eficiencia energetica
Acessibilidade: acessib\w+|9050|rampa\w*|cadeira de rodas|desenho universal
Estruturas e materiais: concreto|estrutura\w*|materia\w+|alvenaria|aco\b|madeira|cobertura\w*
Instalações prediais: instalac\w+|hidrauli\w+|eletric\w+|incendio|esgoto|ar.condicionado|elevador\w*
Paisagismo: paisag\w+|vegetac\w+|jardi\w+|arboriz\w+
Orçamento e gestão de obras: orcament\w+|cronograma|\bbdi\b|\bsinapi\b|licita\w+|fiscaliz\w+|obra\w*
Ética e legislação profissional: \bcau\b|12\.378|codigo de etica|exercicio profissional|responsabilidade tecnica|\brrt\b
''',
'Engenharia Elétrica':r'''
Circuitos elétricos: circuito\w*|resistor\w*|capacitor\w*|indutor\w*|thevenin|norton|kirchhoff|corrente alternada|impedancia|fasor\w*|fator de potencia
Máquinas elétricas: motor\w*|gerador\w*|maquina\w*|rotor|estator|sincron\w+|inducao
Transformadores: transformador\w*
Instalações elétricas: instalac\w+|5410|condutor\w*|disjuntor\w*|eletroduto\w*|luminotecnic\w+|iluminac\w+|\bdr\b|quadro\w*
Sistemas de potência e proteção: sistemas? (?:de potencia|eletricos?)|curto-?circuito|rele\w*|protec\w+|estabilidade|fluxo de (?:carga|potencia)|componentes simetricas
Transmissão, distribuição e subestações: transmiss\w+|distribuic\w+|subestac\w+|linha\w*|\bspda\b|para-?raios
Eletrônica e eletrônica de potência: diodo\w*|transistor\w*|tiristor\w*|retificador\w*|inversor\w*|conversor\w*|amplificador\w*|semiconduto\w+
Controle e automação: controle|realimentac\w+|\bclp\b|automac\w+|laplace|\bpid\b|malha
Eletrônica digital: digita\w+|porta\w* logica\w*|flip-?flop\w*|microcontrolador\w*|microprocessador\w*
Telecomunicações: modulac\w+|antena\w*|sinal|sinais|telecomunic\w+|frequencia\w*|fourier|fibra\w*
Segurança e normas: \bnr-?\s?10\b|aterrament\w+|choque eletrico|seguranca
Energia e tarifas: energia|geracao|fotovoltaic\w+|tarifa\w*|eolic\w+|hidreletric\w+|eficiencia
''',
'Engenharia de Segurança do Trabalho':r'''
Normas regulamentadoras: \bnr[- ]?\d+|norma\w* regulamentadora\w*
CIPA e SESMT: \bcipa\b|\bsesmt\b
Riscos ambientais e PGR: \bppra\b|\bpgr\b|risco\w*|agente\w* (?:fisic|quimic|biologic)\w*|mapa de risco\w*|limite\w* de tolerancia
Insalubridade e periculosidade: insalubr\w+|periculos\w+
Ruído, calor e higiene ocupacional: ruido|calor|\bibutg\b|vibrac\w+|higiene ocupacional|dosimetr\w+|poeira\w*
EPI e EPC: \bepis?\b|\bepcs?\b|protec\w+ (?:individual|coletiva)
Prevenção e combate a incêndio: incendio\w*|extintor\w*|fogo|hidrante\w*|brigada
Acidentes do trabalho: acidente\w*|\bcat\b|investigac\w+|taxa de (?:frequencia|gravidade)
Ergonomia: ergonom\w+|\bler\b|\bdort\b|postura
Trabalho em altura, espaço confinado e eletricidade: altura|confinado\w*|eletricidade|andaime\w*|caldeira\w*|maquina\w*
Saúde ocupacional: \bpcmso\b|exame\w*|doenca\w* ocupaciona\w+|saude
Gestão e legislação: gestao|45001|18001|legislac\w+|\bclt\b|previdenci\w+|aposentadoria especial|\bppp\b
''',
'Comunicação Social':r'''
Jornalismo e redação: jornalis\w+|noticia\w*|reportage\w+|\blead\b|pauta\w*|redac\w+|entrevista\w*|piramide invertida|editoria\w*
Assessoria de imprensa: assessor\w*|release\w*|clipping|coletiva|imprensa|media training|house organ
Teorias da comunicação: teoria\w*|agenda.setting|hipodermica|frankfurt|gatekeep\w+|mcluhan|funcionalis\w+|espiral do silencio|recepc\w+|industria cultural
Publicidade e propaganda: publici\w+|propaganda|midia|campanha\w*|anuncio\w*|briefing|marca\w*|criac\w+
Relações públicas e comunicação organizacional: relac\w+ public\w+|comunicac\w+ (?:organizacional|institucional|integrada|interna)|publico\w*|crise\w*|evento\w*|cerimonial|imagem
Marketing: marketing|segmentac\w+|\b4 ?ps\b
Mídias digitais: digita\w+|rede\w* socia\w+|internet|web|\bseo\b|fake news|podcast\w*|blog\w*
Rádio, TV e audiovisual: radio\w*|televis\w+|video\w*|camera\w*|roteiro\w*|audiovisua\w*|edic\w+|telejorna\w+|plano\w*
Design e produção gráfica: design|diagramac\w+|grafic\w+|tipograf\w+|cor\w*|fotograf\w+|impress\w+|editorac\w+
Legislação e ética: etica|codigo|legislac\w+|direito\w* autora\w+|liberdade de imprensa|\bconar\b|lei
Pesquisa em comunicação: pesquisa\w*|opiniao publica
''',
'Biologia':r'''
Citologia e bioquímica: celula\w*|membrana|mitocond\w+|organela\w*|proteina\w*|enzim\w+|metaboli\w+|respiracao celular|fotossintese|lipidi\w+|carboidrat\w+
Genética e biologia molecular: gene\w*|genetic\w+|\bdna\b|\brna\b|\bpcr\b|cromossom\w+|mutac\w+|alelo\w*|mendel\w*|heranca|transcric\w+|clonage\w+|sequenciament\w+
Ecologia e conservação: ecolog\w+|ecossistema\w*|bioma\w*|populac\w+|cadeia\w* alimentar\w*|nicho|biodiversidade|sucess\w+ ecolog\w+|especies? (?:exotic|ameacad|invasor)\w*|habitat
Zoologia: anima\w+|inset\w+|mamifer\w+|ave\w*|peixe\w*|repte\w+|artropod\w+|vertebrad\w+|molusco\w*|anfibi\w+
Botânica: planta\w*|vegeta\w+|botanic\w+|angiosperm\w+|folha\w*|raiz\w*|xilema|floema|semente\w*|flor\w*
Microbiologia e imunologia: bacteri\w+|virus|vira\w+|fung\w+|microrganism\w+|imun\w+|anticorpo\w*|antigen\w*|cultura\w*
Parasitologia: parasit\w+|protozo\w+|helmint\w+|vetor\w*|hospedeir\w+
Evolução: evoluc\w+|darwin|selecao natural|especiac\w+|filogen\w+
Fisiologia e anatomia: fisiolog\w+|hormon\w+|sangu\w+|sistema (?:nervoso|digest|circula|imun|endocrin)\w*|tecido\w*|musc\w+|orgao\w*
Biotecnologia e laboratório: biotecnolog\w+|transgenic\w+|laboratori\w+|biosseguranc\w+|microscop\w+|eletroforese|cromatograf\w+
Análises clínicas e forenses: hemogram\w+|exame\w*|forense\w*|vestigi\w+|amostra\w*
Meio ambiente e legislação: ambienta\w+|licenciament\w+|poluic\w+|conservac\w+|manejo|\bconama\b
''',
'Geografia':r'''
Cartografia: cartograf\w+|escala|mapa\w*|projec\w+|coordenada\w*|latitude|longitude|sensoriament\w+|\bsig\b
Geomorfologia, solos e geologia: relevo|geomorfolog\w+|solo\w*|eros\w+|rocha\w*|planalto\w*|placas? tectonic\w+|intemperismo
Clima e vegetação: clima\w*|chuva\w*|bioma\w*|vegetac\w+|massa\w* de ar|cerrado|amazoni\w+|caatinga|temperatura
Hidrografia: hidrograf\w+|bacia\w*|rio\w*|agua\w*|aquifer\w+
População e migrações: populac\w+|demograf\w+|migra\w+|natalidade|fecundidade
Urbanização: urban\w+|cidade\w*|metropole\w*|regiao metropolitana
Espaço agrário: agrari\w+|agricol\w+|agricultur\w+|campo|rural|latifundi\w+|terra\b
Indústria, energia e transportes: industri\w+|energi\w+|transporte\w*|petrole\w+
Globalização e geopolítica: globaliz\w+|geopolitic\w+|bloco\w* economic\w+|territori\w+|mercosul|fronteira\w*
Regionalização do Brasil: regiona\w+|nordeste|norte|sudeste|centro-?oeste
Epistemologia e ensino: epistemolog\w+|pensamento geografico|ensino|paisagem|lugar|possibilis\w+|geografia critica
Meio ambiente: ambienta\w+|desmatament\w+|aquecimento
''',
'História':r'''
Brasil Colônia: coloni\w+|capitania\w*|bandeirante\w*|jesuit\w+|escrav\w+|minera\w+|inconfidencia
Brasil Império: brasil imperi\w+|imperio (?:do brasil|brasileiro)|periodo imperial|d\. pedro|primeiro reinado|segundo reinado|periodo regencial|regencias?|independencia do brasil|abolic\w+|guerra do paraguai
Brasil República: republica\w*|vargas|coronelism\w+|tenentism\w+|estado novo|juscelino|\bjk\b|ditadura|regime militar|canudos|redemocratiz\w+|1964
Antiguidade e Idade Média: greg\w+|roma\w*|egit\w+|feuda\w+|medieva\w+|idade media|bizan\w+
Idade Moderna: renasciment\w+|reforma protestante|absolutis\w+|mercantilis\w+|iluminis\w+|revoluc\w+ francesa|navegac\w+
Idade Contemporânea: guerra mundial|nazi\w+|fascis\w+|guerra fria|revoluc\w+ (?:russa|industrial)|socialis\w+|imperialis\w+|globaliz\w+|liberalis\w+
História regional: estado d[eo] |sergip\w+|alagoa\w+|amazon\w+|pernambuc\w+|maranh\w+|goia\w+|parana\w*
Teoria e historiografia: historiograf\w+|annales|fonte\w* historic\w+|memoria|historiador\w*|tempo historico|patrimonio
Ensino de História: ensino de historia|livro didatico|\bpcn\b|\bbncc\b
África e povos indígenas: africa\w*|afro\w*|indigena\w*|quilomb\w+|10\.639
''',
'Fisioterapia':r'''
Fisioterapia respiratória e intensiva: respirat\w+|pulmon\w+|ventilac\w+|\buti\b|\bpeep\b|higiene bronquica|\bdpoc\b|oxigen\w+
Ortopedia e traumato: fratura\w*|ligament\w+|joelho|ombro|coluna|ortoped\w+|lombalgia|tendin\w+|artro\w+|menisc\w+|quadril|tornozelo
Neurofuncional: neurolog\w+|\bavc\b|acidente vascular|parkinson|lesao medular|hemipleg\w+|bobath|esclerose|espasticidade|paralisia cerebral|marcha
Cardiovascular: cardi\w+|vascular\w*|infarto|circula\w+
Pediatria: crianca\w*|bebe\w*|pediatr\w+|recem.nascid\w+|desenvolvimento motor|prematur\w+
Geriatria: idos[oa]\w*|geriatr\w+|queda\w*
Saúde da mulher e uroginecologia: gesta\w+|incontinencia|assoalho pelvico|mastectomia|puerper\w+
Eletrotermofototerapia: eletroterap\w+|ultrassom|\btens\b|laser\w*|ondas curtas|crioterap\w+|termoterap\w+|corrente\w*
Cinesiologia e biomecânica: cinesio\w+|biomecanic\w+|musculo\w*|amplitude de movimento|goniometr\w+|alavanca\w*|articulac\w+
Recursos terapêuticos manuais e hidroterapia: manua\w+|mobilizac\w+|alongament\w+|\bfnp\b|facilitac\w+|massage\w+|hidroterap\w+|\brpg\b
Ergonomia e saúde do trabalhador: ergonom\w+|trabalh\w+|\bler\b|\bdort\b
Órteses, próteses e amputação: ortese\w*|protese\w*|amputa\w+
Ética, legislação e saúde pública: etica|\bcoffito\b|\bsus\b|atencao basica
''',
'Nutrição':r'''
Nutrientes e bioquímica: proteina\w*|lipidi\w+|carboidrat\w+|vitamina\w*|minera\w+|fibra\w*|aminoacido\w*|ferro\b|calcio|digest\w+|absorc\w+
Avaliação nutricional: avaliac\w+ nutricional|antropometr\w+|\bimc\b|circunferencia\w*|estado nutricional|prega\w*|recordatorio
Dietoterapia: dietoterap\w+|dieta\w*|diabet\w+|hipertens\w+|rena\w+|hepatic\w+|obes\w+|cardiopat\w+|celiac\w+|cancer
Nutrição enteral e parenteral: entera\w+|parentera\w+|sonda\w*|terapia nutricional
Nutrição materno-infantil: gestant\w+|aleitament\w+|lactente\w*|crianca\w*|leite materno|alimentac\w+ complementar|nutriz\w*
Alimentação coletiva e gestão de UAN: \buan\b|refeic\w+|cardapio\w*|cozinha|per capita|fator de correc\w+|refeitori\w+|alimentacao coletiva
Higiene e segurança dos alimentos: higien\w+|contaminac\w+|\bappcc\b|boas praticas|\brdc\b|216|toxinfec\w+|salmonel\w+|microrganism\w+|conservac\w+
Tecnologia e técnica dietética: tecnica dietetica|coc\w+|tecnologia de alimentos|gluten|gelatinizac\w+|emuls\w+|rotulage\w+
Saúde pública e políticas: \bpnae\b|\bpnan\b|seguranca alimentar|\bsisvan\b|\bsus\b|guia alimentar|politica\w*|carencia\w*|anemia
Ética e legislação profissional: etica|\bcfn\b|nutricionista
''',
'Políticas Públicas':r'''
Conceitos e tipologias: conceito\w*|tipolog\w+|lowi|distributiv\w+|redistributiv\w+|regulatori\w+|constitutiv\w+
Agenda e formulação: agenda|formulac\w+|kingdon|janela|ator\w*|coaliz\w+|problema\w* public\w+
Implementação: implementac\w+|top.?down|bottom.?up|burocrata\w*
Monitoramento e avaliação: avaliac\w+|monitorament\w+|indicador\w*|marco logico|teoria do programa|impacto|ex.ante
Modelos de decisão: decis\w+|racionalidade|incremental\w*|lata de lixo|garbage
Participação e controle social: participac\w+|conselho\w*|conferencia\w*|controle social|democra\w+
Federalismo e coordenação: federa\w+|intergovernament\w+|descentraliz\w+|coordenac\w+|consorcio\w*
Planejamento e orçamento: planejament\w+|orcament\w+|\bppa\b
Políticas setoriais: saude|educac\w+|assistencia|habitac\w+|ambienta\w+|cultura\w*|ciencia|segur\w+
''',
'Medicina Legal':r'''
Perícias e documentos médico-legais: perici\w+|perit\w+|laudo|parecer|documento\w* medico|atestado|corpo de delito
Traumatologia forense: les\w+|contus\w+|perfur\w+|cortante\w*|incis\w+|equimose\w*|escoriac\w+|queimadura\w*|eletric\w+
Lesões por arma de fogo: arma\w* de fogo|projet\w+|tiro|disparo\w*|tatuagem|esfumaca\w+|balistic\w+
Asfixiologia: asfixi\w+|enforcament\w+|estrangulament\w+|esganadura|afogament\w+|sufocac\w+
Tanatologia: tanatolog\w+|cadaver\w*|rigidez|livor\w*|putrefac\w+|cronotanatognose|morte|obito|necropsia|exumac\w+
Sexologia forense: sexu\w+|himen\w*|conjunc\w+ carnal|gravidez|abort\w+|infanticidi\w+|estupro
Toxicologia: toxic\w+|embriaguez|alcool\w*|droga\w*|veneno\w*
Identificação e antropologia: identificac\w+|papilosc\w+|datilosc\w+|impress\w+ digita\w+|antropolog\w+|\bdna\b|arcada
Psiquiatria e psicologia forense: psiquiatr\w+|imputab\w+|mental|psicopat\w+
''',
'Criminologia':r'''
Conceito, objeto e método: conceito|objeto\w*|metodo\w*|interdisciplin\w+|empiri\w+|ciencia
Escolas criminológicas: escola\w* (?:classica|positiva)|lombroso|ferri|garofalo|beccaria|positivis\w+
Teorias sociológicas do crime: anomia|labell?ing|etiquetament\w+|escola de chicago|associac\w+ diferencial|subcultura\w*|ecologic\w+|sutherland|merton|durkheim|teoria\w* (?:do conflito|do consenso|sociologic)\w*|desorganizac\w+
Vitimologia: vitim\w+
Controle social e prevenção: controle social|prevenc\w+|policia comunitaria|tolerancia zero|janelas quebradas
Modelos de reação ao crime: reac\w+ (?:ao|social)|restaurativ\w+|dissuasori\w+|ressocializ\w+
Criminologia crítica e abolicionismo: critica|abolicionis\w+|minimalis\w+|garantis\w+|radical
Criminalidade contemporânea: colarinho branco|cifra\w*|organizad\w+|cibercrim\w+|violencia
''',
'Legislação de Trânsito':r'''
Infrações e penalidades: infrac\w+|penalidade\w*|multa\w*|medida\w* administrativa\w*|pontuac\w+|suspens\w+ do direito|remocao|autuac\w+
Habilitação: habilitac\w+|\bcnh\b|permissao para dirigir|categoria\w*|condutor\w* habilitad\w+|exame\w*
Normas de circulação: circulac\w+|ultrapassage\w+|preferencia|velocidade|estacionament\w+|conversao|pedestre\w*|ciclista\w*
Sinalização: sinaliz\w+|placa\w*|semafor\w+|gesto\w*
Veículos: registro, licenciamento e equipamentos: licenciament\w+|registro|equipament\w+|\bcrlv\b|\bcrv\b|veiculo\w* (?:de carga|escolar)|peso|dimens\w+
Sistema Nacional de Trânsito: sistema nacional de transito|contran|detran|\bcetran\b|denatran|senatran|competencia\w*|\bjari\b
Crimes de trânsito: crime\w*|homicidio|lesao corporal|embriaguez|alcool\w*|racha
Processo administrativo: recurso\w*|notificac\w+|defesa|processo administrativo|prazo\w*
Educação e primeiros socorros: educac\w+|primeiros socorros|direcao defensiva|acidente\w*
''',
'Direito Internacional e Cooperação Penal':r'''
Tratados internacionais: tratado\w*|convencao de viena|ratificac\w+|reserva\w*|denuncia do tratado
Extradição, expulsão e deportação: extradi\w+|expuls\w+|deportac\w+|entrega|repatriac\w+
Migração, asilo e refúgio: migra\w+|asilo|refugi\w+|13\.445|visto\w*|estrangeir\w+|nacionalidade
Cooperação jurídica internacional: cooperac\w+|carta\w* rogatoria\w*|auxilio direto|interpol|homologac\w+
Organizações internacionais: \bonu\b|nacoes unidas|\boea\b|organizac\w+ internaciona\w+|mercosul|\bomc\b
Tribunal Penal Internacional: tribunal penal internacional|estatuto de roma|genocidio
Convenções penais: palermo|merida|trafico de pessoas|convenc\w+|crime transnacional
Direito do mar e espaços internacionais: mar territorial|zona economica|montego|espaco aereo|plataforma continental
Imunidades e sujeitos: imunidade\w*|diplomat\w+|consul\w+|sujeito\w* de direito internacional|embaixad\w+
Fontes: fonte\w*|costume\w*|jus cogens|principios gerais
''',
}
def sem(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
TIR=re.compile(r'\b(?:acerca d\w+|a respeito d\w+|julgue \w+ \w+|itens? (?:a seguir|que se segue\w*|subsequentes?|seguintes?))')
R={}
for d,t in T.items():
    R[d]=[]
    for l in t.strip().split('\n'):
        # o nome do assunto pode ter dois-pontos: os termos vêm depois do último ": "
        n,x=l.rsplit(': ',1);R[d].append((n,re.compile(r'(?<!\w)(?:'+x+')')))
NOMES={d:[n for n,_ in l] for d,l in R.items()}
def pontos(m,q):
    P={};com=TIR.sub(' ',sem(q.get('tx') or ''));en=sem(q['q']);op=sem(' '.join(q.get('o') or []))
    # o comando costuma dizer o assunto na última frase; o texto longo antes dele pesa menos
    fim=com[-330:];ini=com[:-330]
    for n,x in R[m]:
        s=0
        for t,w in((en,2.2),(fim,2.6),(ini,.7),(op,.8)):
            v={y.group(0) for y in x.finditer(t)};s+=w*sum(min(2.2,.7+len(y)/14) for y in sorted(v,key=len,reverse=True)[:3])
        if s:P[n]=s
    return P
def assunto(m,q,ja=''):
    """nome do assunto, ou '' quando não há segurança"""
    if m not in R:return ja or ''
    if ja:
        if ja in NOMES[m]:return ja
        P=pontos(m,{'q':ja});
        return max(P,key=P.get) if P else ja
    P=sorted(pontos(m,q).items(),key=lambda x:-x[1])
    if not P or P[0][1]<1.9:return ''
    if len(P)>1 and P[0][1]<P[1][1]*1.12:return ''
    return P[0][0]
if __name__=='__main__':
    print(sum(len(x) for x in NOMES.values()),'assuntos em',len(R),'disciplinas')
    for m,t in (('Direito Processual Civil','Da decisão interlocutória que versar sobre tutela provisória cabe agravo de instrumento.'),('Direito Processual Civil','A apelação terá efeito suspensivo.'),('Direito Penal','O agente que subtrai coisa alheia mediante violência comete roubo.'),('Direito Civil','É anulável o negócio jurídico por estado de perigo.'),('Medicina','O tratamento da pré-eclâmpsia grave inclui sulfato de magnésio na gestante.')):print(m,'>',assunto(m,{'q':t}))
