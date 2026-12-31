"""Disciplina pelo comando da questão ("Acerca de licitações, julgue os itens"): só vale quando o comando aponta para uma matéria só."""
import re
R=lambda x:re.compile(x,re.I)
CMD=[(n,R(x)) for n,x in (
('Direito Constitucional',r'direitos? (?:e|,)? ?(?:deveres|garantias) (?:individuais|fundamentais)|garantias fundamentais|organiza[çc][ãa]o pol[íi]tico-administrativa|fun[çc][õo]es essenciais [àa] justi[çc]a|controle (?:difuso|concentrado|abstrato)? ?d[ea] constitucionalidade|processo legislativo|poder constituinte|direitos? (?:sociais|pol[íi]ticos)\b|nacionalidade|rem[ée]dios constitucionais|aplicabilidade das normas constitucionais|direito constitucional|Poderes? (?:Legislativo|Executivo|Judici[áa]rio)|disposi[çc][õo]es constitucionais'),
('Direito Administrativo',r'licita[çc]|14\.133|8\.666|10\.520|13\.303|8\.987|11\.079|9\.784|8\.112|8\.429|parcerias? p[úu]blico-privadas?|concess[ãõ][oe]s? (?:e permiss|de servi[çc]os? p)|atos? administrativos?|improbidade|controle (?:interno e externo )?da administra[çc][ãa]o|poderes? (?:da administra|administrativos?|de pol[íi]cia|disciplinar|hier[áa]rquico)|contratos? administrativos?|processo administrativo(?! fiscal| digit)|bens p[úu]blicos|responsabilidade civil do Estado|interven[çc][ãa]o do Estado na propriedade|desapropria|direito administrativo|agentes p[úu]blicos|administra[çc][ãa]o (?:direta|indireta)|servi[çc]os p[úu]blicos'),
('Administração Financeira e Orçamentária',r'or[çc]amento p[úu]blico|or[çc]ament[áa]ri[ao]s?\b|or[çc]amento-programa|receitas? (?:e|[àa]s?) ?(?:da |das )?despesas? p[úu]blicas?|(?:receita|despesa)s? p[úu]blicas?|responsabilidade fiscal|101/2000|4\.320|restos a pagar|suprimento de fundos|plano plurianual|\b(?-i:LDO)\b|\b(?-i:LOA)\b|\b(?-i:PPA)\b|\b(?-i:SIAFI)\b|ciclo or[çc]ament|cr[ée]ditos adicionais|d[íi]vida ativa'),
('Direito Tributário',r'direito tribut[áa]rio|tributos?\b|tribut[áa]ri[oa]s?\b|impostos?\b|ICMS|\b(?-i:ISSQN?)\b|\b(?-i:CSLL)\b|EFD-|reten[çc][õo]es? (?:na fonte|tribut)|obriga[çc][õo]es fiscais|\b(?-i:IRRF)\b|\b(?-i:IRPJ)\b'),
('Direito Penal',r'direito penal|c[óo]digo penal|crimes? contra|teoria (?:do|geral do) crime|tipicidade|ilicitude|culpabilidade|concurso de (?:pessoas|crimes|agentes)|extin[çc][ãa]o da punibilidade|aplica[çc][ãa]o da (?:lei )?pena'),
('Direito Processual Penal',r'processo penal|processual penal|inqu[ée]rito policial|a[çc][ãa]o penal|pris[ãa]o (?:em flagrante|preventiva|tempor[áa]ria)|provas? no processo penal'),
('Legislação Penal Especial',r'desarmamento|10\.826|11\.343|lei de drogas|maria da penha|11\.340|9\.455|crimes hediondos|8\.072|abuso de autoridade|13\.869|12\.850|execu[çc][ãa]o penal|7\.210|lavagem de (?:dinheiro|capitais)'),
('Direitos Humanos',r'direitos humanos|S[ãa]o Jos[ée] da Costa Rica|Regras de Mandela'),
('Direito Civil',r'direito civil|c[óo]digo civil|neg[óo]cios? jur[íi]dicos?|direitos? reais|responsabilidade civil(?! do Estado)|direito das (?:coisas|sucess|obriga)|personalidade jur[íi]dica|LINDB'),
('Direito Processual Civil',r'processo civil|processual civil|tutela (?:provis[óo]ria|de urg[êe]ncia)|\b(?-i:CPC)\b|recursos no processo'),
('Direito do Trabalho',r'direito (?:individual |coletivo )?do trabalho|\b(?-i:CLT)\b|contrato (?:individual )?de trabalho|rela[çc][ãa]o de emprego|aviso pr[ée]vio|jornada de trabalho|direitos trabalhistas'),
('Direito Previdenciário',r'previdenci[áa]ri[oa]|seguridade social|8\.213|8\.212|regime pr[óo]prio de previd|benef[íi]cios da previd'),
('Direito Ambiental',r'direito ambiental|licenciamento ambiental|legisla[çc][ãa]o ambiental|9\.605|12\.651|unidades de conserva[çc]|9\.985|pol[íi]tica nacional do meio ambiente|6\.938|recursos h[íi]dricos|9\.433'),
('Direito Urbanístico',r'Estatuto da Cidade|10\.257|parcelamento do solo|6\.766|plano diretor'),
('Direito do Consumidor',r'c[óo]digo de defesa do consumidor|direito do consumidor|8\.078'),
('Direito da Criança e do Adolescente',r'Estatuto da Crian[çc]a|\b(?-i:ECA)\b|conselho tutelar|8\.069|trabalho infanto|14\.344'),
('Contabilidade',r'contabilidade|cont[áa]b(?:il|eis)|balan[çc]o patrimonial|demonstra[çc][õo]es (?:financeiras|cont)|provis[õo]es e d?[oe]?s? ?passivos|ativos? (?:imobilizado|intang[íi]vel|circulante)|\b(?-i:NBC)\b|\bCPC \d|\b(?-i:MCASP)\b|patrim[ôo]nio l[íi]quido|escritura[çc][ãa]o|mensura[çc][ãa]o de (?:ativos|passivos)|custeio|custos? (?:fixos?|vari[áa]ve)'),
('Auditoria e Controle',r'auditoria|controles? internos?|\b(?-i:COSO)\b|gest[ãa]o de riscos|processo de gest[ãa]o de riscos|avalia[çc][ãa]o de riscos|\b(?-i:TCU)\b|tribuna(?:l|is) de contas|ISO 31000'),
('Tecnologia da Informação',r'bancos? de dados|\bSGBD|\bSQL\b|NoSQL|\bETL\b|data (?:lake|warehouse|mining)|business intelligence|engenharia de software|\bScrum\b|\b(?-i:UML)\b|\bAPIs?\b|\b(?-i:REST)\b|\bHTTP|\b(?-i:ITIL)\b|\b(?-i:COBIT)\b|ISO(?:/IEC)? ?(?:27\d\d\d|20000|38500|22301|12207)|redes de computadores|\b(?-i:DNS)\b|\bTCP|cloud|virtualiza[çc]|sistemas? operaciona(?:l|is)|seguran[çc]a da informa[çc][ãa]o|seguran[çc]a cibern|criptogr|certifica[çc][ãa]o digital|linguagens? de programa|\bJava(?:script)?\b|\bPython\b|\bDevOps\b|\bdocker\b|kubernetes|desenvolvimento (?:de|web|[áa]gil)|orientad[oa]s? a objetos|arquitetura (?:de (?:software|computadores|dados)|MVC)|governan[çc]a de (?:TI|dados)|intelig[êe]ncia artificial|aprendizado de m[áa]quina|machine learning|ci[êe]ncia de dados|estruturas? de dados|testes de software|requisitos (?:de software|funcionais)|m[ée]tricas de software|pontos de fun[çc]|metadados|servi[çc]os de diret[óo]rio|Active Directory|LDAP|web standards|gest[ãa]o de conte[úu]do|portal web|big data|front-?end|back-?end|microsservi[çc]os'),
('Informática',r'Windows (?:1\d|7|8)|Microsoft (?:Word|Excel|Office|365)|LibreOffice|editor(?:es)? de textos?|planilhas? eletr|navegadores?|internet e intranet|no[çc][õo]es de inform[áa]tica|correio eletr[ôo]nico|\b(?-i:SEI)\b'),
('Língua Portuguesa',r'aspectos (?:gramaticais|lingu[íi]sticos)|(?:ideias|sentidos|estruturas? lingu)[^.]{0,40} texto|(?:do|no|ao) texto (?:precedente|anterior|apresentado|CG|CB|\d)[^.]{0,40}(?:sentido|gramatic|ideias|coes)|reda[çc][ãa]o oficial|correspond[êe]ncias? oficia|sintaxe|concord[âa]ncia|reg[êe]ncia|crase|pontua[çc][ãa]o|Manual de Reda'),
('Raciocínio Lógico',r'racioc[íi]nio l[óo]gico|proposi[çc][õo]es|l[óo]gica (?:sentencial|proposicional|de primeira)|tabela-verdade|argumento l[óo]gico'),
('Matemática',r'matem[áa]tica financeira|juros (?:simples|compostos)|progress[ãa]o (?:aritm|geom)|an[áa]lise combinat|geometria|trigonom|polin[ôo]mio|fun[çc][ãa]o (?:afim|quadr[áa]tica|f\()'),
('Estatística',r'estat[íi]stic|probabilidade|regress[ãa]o linear|amostragem|vari[áa]ve(?:l|is) aleat|distribui[çc][ãa]o (?:normal|binomial|de Poisson|amostral)|infer[êe]ncia|s[ée]ries? temporal|estimador'),
('Economia',r'microeconomi|macroeconomi|economia (?:brasileira|do setor|pol[íi]tica)|elasticidade|pol[íi]tica (?:monet[áa]ria|fiscal|cambial)|\b(?-i:PIB)\b|contas nacionais|oferta e (?:a )?demanda|infla[çc][ãa]o'),
('Administração Geral e Pública',r'gest[ãa]o (?:de pessoas|organizacional|p[úu]blica|de projetos?|de processos?|estrat[ée]gica|da qualidade|de contratos|por compet|do conhecimento)|modelagem de processo|(?:acerca|respeito) d[ea] administra[çc][ãa]o[,.]|planejamento (?:estrat[ée]gico|organizacional|da gest)|teorias? (?:da|das|geral da) (?:administra|organiza)|comportamento organizacional|cultura organizacional|clima organizacional|estruturas? organizaciona|lideran[çc]a|motiva[çc][ãa]o|tomada de decis[ãa]o|avalia[çc][ãa]o de desempenho|governan[çc]a (?:corporativa|p[úu]blica)|administra[çc][ãa]o p[úu]blica gerencial|balanced scorecard|fun[çc][õo]es (?:da|de) administra|processo organizacional|recrutamento e sele'),
('Administração de Materiais',r'administra[çc][ãa]o de materia|classifica[çc][ãa]o de materia|gest[ãa]o de (?:estoques?|materia|patrim|suprimentos)|log[íi]stica|curva ABC|almoxarifado|recursos materiais'),
('Políticas Públicas',r'pol[íi]ticas p[úu]blicas'),
('Arquivologia',r'arquiv[íi]stic|arquivolog|gest[ãa]o (?:de documentos|documental)|temporalidade|arquivos? (?:corrente|permanente|intermedi)'),
('Ética no Serviço Público',r'[ée]tica (?:no servi|na administra|do servidor|profissional do servidor)|1\.171|c[óo]digo de [ée]tica do servidor'),
('Segurança Institucional',r'seguran[çc]a (?:de dignit[áa]rios|corporativa|institucional|patrimonial)|defesa pessoal|combate a inc[êe]ndio|primeiros socorros|incidentes cr[íi]ticos|gerenciamento de crises?|armamento|dire[çc][ãa]o defensiva|sistemas de detec[çc][ãa]o e alarme'),
('Inteligência',r'atividade de intelig|contrainteligência|doutrina nacional de intelig'),
('Conhecimentos Pedagógicos',r'\b(?-i:BNCC)\b|base nacional comum|diretrizes e bases|\b(?-i:LDB)\b|9\.394|projeto pol[íi]tico-pedag|tend[êe]ncias pedag|did[áa]tica|avalia[çc][ãa]o (?:da|de) aprendizagem|educa[çc][ãa]o (?:inclusiva|especial|infantil|b[áa]sica)|curr[íi]culo'),
('Saúde Pública',r'Sistema [ÚU]nico de Sa[úu]de|\b(?-i:SUS)\b|sa[úu]de (?:p[úu]blica|coletiva)|aten[çc][ãa]o (?:b[áa]sica|prim[áa]ria)|vigil[âa]ncia (?:sanit|epidem|em sa)|epidemiolog|8\.080|8\.142'),
('Engenharia Elétrica',r'circuitos? el[ée]tric|instala[çc][õo]es el[ée]tric|(?:baixa|m[ée]dia|alta) tens[ãa]o|transformadores|geradores? el[ée]tric|aterramento|energia el[ée]trica|efici[êe]ncia energ|an[áa]lise de circuitos|motores? (?:el[ée]tric|de indu)|sistemas? de pot[êe]ncia|condutores el[ée]tric'),
('Engenharia Civil',r'constru[çc][ãa]o civil|funda[çc][õo]es|concreto|mec[âa]nica dos solos|or[çc]amento de obras|obras (?:p[úu]blicas|e servi[çc]os de engenharia|de saneamento)|estruturas de (?:a[çc]o|madeira|concreto)|instala[çc][õo]es hidr|pavimenta[çc]|per[íi]cias de engenharia|canteiro de obra'),
('Engenharia de Segurança do Trabalho',r'seguran[çc]a (?:e sa[úu]de )?(?:do|no) trabalho|normas? regulamentadoras?|\bNR[- ]?\d|\b(?-i:EPIs?)\b|\b(?-i:CIPA)\b|insalubridade|periculosidade'),
('Engenharia Cartográfica e Geoprocessamento',r'geoprocessamento|geod[ée]s|fotogrametr|sensoriamento remoto|topogr[áa]fic|cartogr[áa]f|georreferenc|fotointerpreta|geoinforma|coordenadas geogr|dados espaciais|\bagrimensor|modelagem digital do terreno|\b(?-i:SIG)\b'),
('Biologia',r'\b(?-i:DNA)\b|\b(?-i:RNA)\b|\b(?-i:PCR)\b|CRISPR|bioinform|g[êe]nic|gen[ée]tic|metagenom|prote[íi]nas|sementes|germina[çc]|biodiversidade|biotecnolog|ecossistem|microbiolog'),
('Física',r'espectroscop|microsc[óo]p|radiometria|fotometria|fibras? [óo]pticas?|sistemas? (?:de v[áa]cuo|[óo]pticos)|filmes finos|bombas? de v[áa]cuo|laser|lentes?\b|telesc[óo]p|termodin[âa]mica|eletromagnet'),
('Comunicação Social',r'jornalis|assessoria de (?:imprensa|comunica)|comunica[çc][ãa]o (?:p[úu]blica|organizacional|social|institucional)|rela[çc][õo]es p[úu]blicas|publicidade|m[íi]dias sociais'),
('Serviço Social',r'servi[çc]o social|assistentes? sociais?|assist[êe]ncia social|\b(?-i:SUAS)\b|\b(?-i:LOAS)\b|8\.742'),
('Criminologia',r'criminolog|vitimolog'),('Medicina Legal',r'medicina legal|tanatolog|traumatologia forense|balística'),
('Criminalística',r'criminal[íi]stica|local de crime|cadeia de cust[óo]dia'),
('Legislação de Trânsito',r'C[óo]digo de Tr[âa]nsito|\b(?-i:CTB)\b|\b(?-i:CONTRAN)\b'),
('Direito Empresarial',r'direito empresarial|sociedades? (?:an[ôo]nimas?|limitadas?|empres[áa]rias?)|fal[êe]ncia|recupera[çc][ãa]o judicial|t[íi]tulos de cr[ée]dito'),
('Direito Eleitoral',r'direito eleitoral|c[óo]digo eleitoral|propaganda eleitoral|inelegibilidade|partidos pol[íi]ticos'),
)]
JUL=re.compile(r'[^.?!]*\bjulgu?e[^.]*\.?|[^.?!]*\bassinale a op[çc][ãa]o[^.]*\.?',re.I)
FORTE={'Tecnologia da Informação','Engenharia Cartográfica e Geoprocessamento','Contabilidade','Administração Financeira e Orçamentária','Direito Administrativo','Direito Constitucional','Direito Tributário','Direito Penal','Direito Processual Penal','Direito Civil','Direito Processual Civil','Direito do Trabalho','Direito Previdenciário','Direitos Humanos','Direito da Criança e do Adolescente','Legislação Penal Especial','Arquivologia','Estatística','Biologia','Conhecimentos Pedagógicos','Administração Geral e Pública','Auditoria e Controle','Direito do Consumidor','Direito Eleitoral','Direito Empresarial','Legislação de Trânsito'}
VENCE=[('Direito Administrativo','Engenharia Civil'),('Administração Financeira e Orçamentária','Direito Constitucional'),('Direitos Humanos','Direito Constitucional'),('Direito Tributário','Direito Constitucional'),('Direito Penal','Direito Administrativo'),('Direito Urbanístico','Direito Administrativo'),('Tecnologia da Informação','Informática'),('Auditoria e Controle','Administração Geral e Pública'),('Direito Constitucional','Direito Administrativo')]
INI=re.compile(r'(?:Acerca|A respeito|Com rela|Em rela|No que|Quanto|Com base|[ÀA] luz|Consider|De acordo|Tendo em vista|Com refer|Segundo|Conforme|Relativamente|Sobre|Julgue|Consoante|Com fundamento|No tocante|No [âa]mbito)[^?!]*')
URL=re.compile(r'https?\s*:\s*/\s*/\s*\S+(?:\s+\S*[/_=?%-]\S*)*|\bwww\.\S+|<[^<>]{0,300}>',re.I)      # endereço de página não diz a matéria ("http" não é informática)
def acha(t):
    t=URL.sub(' ',t);r=[n for n,x in CMD if x.search(t)]
    for a,b in VENCE:
        if a in r and b in r:r.remove(b)
    return r
def comando(q,todo=False):
    """todo=False: só a frase do comando. todo=True: a questão inteira, e só para matéria de termo inconfundível."""
    tx,t=q.get('tx') or '',q['q']
    if todo:r=acha(' '.join([tx,t,*(q.get('o') or [])]));return r[0] if len(r)==1 and r[0] in FORTE else ''
    base=tx if re.search('julgue',tx,re.I) else t
    fr=[x for x in re.split(r'(?<=[a-zà-ú)][.!?])\s+(?=[A-ZÀ-Ú])',base) if re.search(r'\bjulgue|\bassinale|\bé correto afirmar',x,re.I) and INI.match(x.strip())]
    r=acha(' '.join(fr)) if fr else []
    return r[0] if len(r)==1 else ''

DC=dict(CMD)
def provas_de(m,t):
    """quantos termos diferentes da matéria m aparecem no texto"""
    return len({z.lower() for z in(x.group(0) for x in DC[m].finditer(URL.sub(' ',t))) if len(z)>2}) if m in DC else 0
