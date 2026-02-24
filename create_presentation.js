const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');

async function createPresentation() {
    const pptx = new pptxgen();
    pptx.layout = 'LAYOUT_16x9';
    pptx.author = 'Churn Prediction System';
    pptx.title = 'Sistema de Predição de Churn';
    pptx.subject = 'Identificação Proativa de Clientes em Risco';
    pptx.company = 'AM Consultoria';

    // Slide 1: Título
    const slide1 = pptx.addSlide();
    slide1.bkgd = { color: '1C2833' };
    slide1.addText('Sistema de Predição de Churn', {
        x: 0.5, y: 1.5, w: 9, h: 1,
        fontSize: 44, bold: true, color: 'FFFFFF', align: 'center'
    });
    slide1.addShape(pptx.shapes.RECTANGLE, {
        x: 3.5, y: 2.7, w: 3, h: 0.12,
        fill: { color: '3498DB' }
    });
    slide1.addText('Identificação Proativa de Clientes em Risco', {
        x: 0.5, y: 3, w: 9, h: 0.6,
        fontSize: 24, color: 'AAB7B8', align: 'center'
    });
    slide1.addText('Janeiro 2026', {
        x: 0.5, y: 4.5, w: 9, h: 0.4,
        fontSize: 18, color: '5DADE2', align: 'center'
    });

    // Slide 2: O Problema
    const slide2 = pptx.addSlide();
    slide2.bkgd = { color: 'F4F6F6' };
    slide2.addShape(pptx.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 1, fill: { color: '1C2833' } });
    slide2.addText('O Problema do Churn', {
        x: 0.5, y: 0.2, w: 9, h: 0.6,
        fontSize: 28, bold: true, color: 'FFFFFF'
    });

    // Cards esquerda
    const problems = [
        { title: 'Perda de Receita', desc: 'Clientes que cancelam representam perda direta de MRR' },
        { title: 'Falta de Visibilidade', desc: 'Sem sistema preditivo, cancelamentos são detectados tarde' },
        { title: 'Ação Reativa', desc: 'Equipes comerciais sem priorização baseada em risco' }
    ];
    problems.forEach((p, i) => {
        slide2.addShape(pptx.shapes.RECTANGLE, {
            x: 0.5, y: 1.3 + i * 1.1, w: 4.5, h: 0.9,
            fill: { color: 'FFFFFF' }, line: { color: 'E5E8E8', pt: 1 }
        });
        slide2.addShape(pptx.shapes.RECTANGLE, {
            x: 0.5, y: 1.3 + i * 1.1, w: 0.1, h: 0.9,
            fill: { color: '3498DB' }
        });
        slide2.addText(p.title, { x: 0.8, y: 1.35 + i * 1.1, w: 4, h: 0.35, fontSize: 14, bold: true, color: '1C2833' });
        slide2.addText(p.desc, { x: 0.8, y: 1.7 + i * 1.1, w: 4, h: 0.35, fontSize: 11, color: '5D6D7E' });
    });

    // Cards direita - Estatísticas
    const stats = [
        { value: '2.483', label: 'Churns em 2025', color: '3498DB' },
        { value: '5.845', label: 'Contratos Ativos', color: '2E4053' },
        { value: '~42%', label: 'Taxa de Churn', color: '2E4053' }
    ];
    stats.forEach((s, i) => {
        slide2.addShape(pptx.shapes.RECTANGLE, {
            x: 5.5, y: 1.3 + i * 1.1, w: 4, h: 0.9,
            fill: { color: s.color }
        });
        slide2.addText(s.value, { x: 5.5, y: 1.35 + i * 1.1, w: 4, h: 0.5, fontSize: 32, bold: true, color: 'FFFFFF', align: 'center' });
        slide2.addText(s.label, { x: 5.5, y: 1.8 + i * 1.1, w: 4, h: 0.3, fontSize: 12, color: 'FFFFFF', align: 'center' });
    });

    // Slide 3: Arquitetura
    const slide3 = pptx.addSlide();
    slide3.bkgd = { color: 'F4F6F6' };
    slide3.addShape(pptx.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 1, fill: { color: '1C2833' } });
    slide3.addText('Arquitetura da Solução', {
        x: 0.5, y: 0.2, w: 9, h: 0.6,
        fontSize: 28, bold: true, color: 'FFFFFF'
    });

    // Pipeline boxes
    const pipeline = [
        { title: 'Base Ativa', desc: '5.845 contratos', highlight: false },
        { title: 'Consolidação', desc: 'Features calculadas', highlight: false },
        { title: 'Scoring', desc: '7 fatores de risco', highlight: true },
        { title: 'Dashboard', desc: 'Lista priorizada', highlight: false }
    ];
    pipeline.forEach((p, i) => {
        const x = 0.5 + i * 2.4;
        slide3.addShape(pptx.shapes.ROUNDED_RECTANGLE, {
            x: x, y: 1.3, w: 2, h: 0.9,
            fill: { color: p.highlight ? 'EBF5FB' : 'FFFFFF' },
            line: { color: p.highlight ? '3498DB' : 'E5E8E8', pt: 2 },
            rectRadius: 0.1
        });
        slide3.addText(p.title, { x: x, y: 1.4, w: 2, h: 0.35, fontSize: 12, bold: true, color: '1C2833', align: 'center' });
        slide3.addText(p.desc, { x: x, y: 1.75, w: 2, h: 0.3, fontSize: 10, color: '5D6D7E', align: 'center' });
        if (i < 3) {
            slide3.addText('→', { x: x + 2, y: 1.5, w: 0.4, h: 0.4, fontSize: 24, color: '3498DB', align: 'center' });
        }
    });

    // Process steps
    const steps = [
        { num: '1', title: 'Coleta de Dados', desc: 'Integração com Base Ativa, Conexões e histórico de Churn' },
        { num: '2', title: 'Feature Engineering', desc: 'Cálculo de tempo_meses, dias_vencto, prazo, flags de tipo' },
        { num: '3', title: 'Modelo de Scoring', desc: 'Score 0-100 baseado em vencimento, idade, valor, cidade' },
        { num: '4', title: 'Priorização', desc: 'Classificação em Crítico, Alto, Médio, Baixo risco' }
    ];
    steps.forEach((s, i) => {
        const x = 0.5 + i * 2.4;
        slide3.addShape(pptx.shapes.RECTANGLE, {
            x: x, y: 2.6, w: 2.2, h: 1.8,
            fill: { color: 'FFFFFF' }, line: { color: 'E5E8E8', pt: 1 }
        });
        slide3.addShape(pptx.shapes.RECTANGLE, {
            x: x, y: 2.6, w: 2.2, h: 0.08,
            fill: { color: '3498DB' }
        });
        slide3.addText(s.num, { x: x, y: 2.75, w: 0.4, h: 0.35, fontSize: 14, bold: true, color: '3498DB' });
        slide3.addText(s.title, { x: x + 0.1, y: 3.1, w: 2, h: 0.3, fontSize: 12, bold: true, color: '1C2833' });
        slide3.addText(s.desc, { x: x + 0.1, y: 3.4, w: 2, h: 0.8, fontSize: 10, color: '5D6D7E', valign: 'top' });
    });

    // Slide 4: Modelo de Scoring
    const slide4 = pptx.addSlide();
    slide4.bkgd = { color: 'F4F6F6' };
    slide4.addShape(pptx.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 1, fill: { color: '1C2833' } });
    slide4.addText('Modelo de Scoring (0-100 pts)', {
        x: 0.5, y: 0.2, w: 9, h: 0.6,
        fontSize: 28, bold: true, color: 'FFFFFF'
    });

    // Fatores de risco
    const factors = [
        { weight: '25', title: 'Vencimento do Contrato', desc: 'Contratos vencidos ou próximos ao término' },
        { weight: '20', title: 'Idade do Cliente', desc: 'Clientes novos têm maior risco' },
        { weight: '18', title: 'Tipo de Contrato', desc: 'Last Mile e contratos de curta duração' },
        { weight: '15', title: 'Valor Mensal', desc: 'Contratos R$0 ou baixo valor' },
        { weight: '8', title: 'Cidade', desc: 'Cidades com histórico alto de churn' }
    ];
    factors.forEach((f, i) => {
        const y = 1.2 + i * 0.68;
        slide4.addShape(pptx.shapes.RECTANGLE, {
            x: 0.5, y: y, w: 5.2, h: 0.58,
            fill: { color: 'FFFFFF' }, line: { color: 'E5E8E8', pt: 1 }
        });
        slide4.addShape(pptx.shapes.ROUNDED_RECTANGLE, {
            x: 0.6, y: y + 0.1, w: 0.6, h: 0.4,
            fill: { color: '3498DB' }, rectRadius: 0.05
        });
        slide4.addText(f.weight, { x: 0.6, y: y + 0.1, w: 0.6, h: 0.4, fontSize: 14, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle' });
        slide4.addText(f.title, { x: 1.4, y: y + 0.05, w: 4, h: 0.28, fontSize: 13, bold: true, color: '1C2833' });
        slide4.addText(f.desc, { x: 1.4, y: y + 0.32, w: 4, h: 0.22, fontSize: 10, color: '5D6D7E' });
    });

    // Níveis de classificação
    const levels = [
        { icon: '🔴', title: 'CRÍTICO ≥ 60 pts', desc: 'Contato imediato', bgColor: 'FDEDED', titleColor: 'DC2626' },
        { icon: '🟠', title: 'ALTO 45-59 pts', desc: 'Contato em 7 dias', bgColor: 'FFF4EC', titleColor: 'F97316' },
        { icon: '🟡', title: 'MÉDIO 30-44 pts', desc: 'Monitorar', bgColor: 'FEF9E7', titleColor: 'CA8A04' },
        { icon: '🟢', title: 'BAIXO < 30 pts', desc: 'Manutenção padrão', bgColor: 'EAFAF1', titleColor: '16A34A' }
    ];
    levels.forEach((l, i) => {
        const y = 1.2 + i * 0.85;
        slide4.addShape(pptx.shapes.ROUNDED_RECTANGLE, {
            x: 6, y: y, w: 3.5, h: 0.75,
            fill: { color: l.bgColor }, rectRadius: 0.1
        });
        slide4.addText(l.icon, { x: 6.1, y: y + 0.15, w: 0.4, h: 0.4, fontSize: 18 });
        slide4.addText(l.title, { x: 6.6, y: y + 0.15, w: 2.7, h: 0.3, fontSize: 13, bold: true, color: l.titleColor });
        slide4.addText(l.desc, { x: 6.6, y: y + 0.45, w: 2.7, h: 0.25, fontSize: 10, color: '5D6D7E' });
    });

    // Slide 5: Resultados
    const slide5 = pptx.addSlide();
    slide5.bkgd = { color: 'F4F6F6' };
    slide5.addShape(pptx.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 1, fill: { color: '1C2833' } });
    slide5.addText('Resultados - Clientes em Risco', {
        x: 0.5, y: 0.2, w: 9, h: 0.6,
        fontSize: 28, bold: true, color: 'FFFFFF'
    });

    // KPIs
    const kpis = [
        { value: '10', label: 'Clientes Críticos', color: 'DC2626' },
        { value: '130', label: 'Alto Risco', color: 'F97316' },
        { value: '140', label: 'Total para Ação', color: '3498DB' },
        { value: 'R$ 42.538', label: 'MRR em Risco', color: '22C55E' }
    ];
    kpis.forEach((k, i) => {
        const x = 0.5 + i * 2.4;
        slide5.addShape(pptx.shapes.RECTANGLE, {
            x: x, y: 1.2, w: 2.2, h: 1.1,
            fill: { color: 'FFFFFF' }, line: { color: 'E5E8E8', pt: 1 }
        });
        slide5.addShape(pptx.shapes.RECTANGLE, {
            x: x, y: 1.2, w: 2.2, h: 0.1,
            fill: { color: k.color }
        });
        slide5.addText(k.value, { x: x, y: 1.4, w: 2.2, h: 0.5, fontSize: k.value.length > 5 ? 24 : 32, bold: true, color: k.color, align: 'center' });
        slide5.addText(k.label, { x: x, y: 1.9, w: 2.2, h: 0.3, fontSize: 11, color: '5D6D7E', align: 'center' });
    });

    // Tabela de exemplo
    const tableData = [
        [{ text: 'Cliente', options: { fill: { color: '1C2833' }, color: 'FFFFFF', bold: true } },
        { text: 'Contrato', options: { fill: { color: '1C2833' }, color: 'FFFFFF', bold: true } },
        { text: 'Valor', options: { fill: { color: '1C2833' }, color: 'FFFFFF', bold: true } },
        { text: 'Score', options: { fill: { color: '1C2833' }, color: 'FFFFFF', bold: true } },
        { text: 'Motivo', options: { fill: { color: '1C2833' }, color: 'FFFFFF', bold: true } }],
        ['ASSOCIACAO COMERCIAL', '7853', 'R$ 0,00', '71 CRÍTICO', 'Vencimento, Idade, Valor'],
        ['EMPRESA EXEMPLO 1', '5421', 'R$ 350,00', '65 CRÍTICO', 'Vencimento, Cidade'],
        ['EMPRESA EXEMPLO 2', '6102', 'R$ 1.200,00', '52 ALTO', 'Idade, Last Mile']
    ];
    slide5.addTable(tableData, {
        x: 0.5, y: 2.5, w: 9, h: 2,
        colW: [2.5, 1.2, 1.2, 1.5, 2.6],
        border: { pt: 1, color: 'DDDDDD' },
        fontSize: 10,
        align: 'center',
        valign: 'middle',
        fill: { color: 'FFFFFF' }
    });

    // Slide 6: Próximos Passos
    const slide6 = pptx.addSlide();
    slide6.bkgd = { color: '1C2833' };
    slide6.addText('Próximos Passos', {
        x: 0.5, y: 0.8, w: 9, h: 0.8,
        fontSize: 36, bold: true, color: 'FFFFFF', align: 'center'
    });

    const nextSteps = [
        { num: '1', title: 'Acessar Dashboard', desc: 'Abrir dashboard_retencao.html' },
        { num: '2', title: 'Contatar Críticos', desc: '10 clientes para ação imediata' },
        { num: '3', title: 'Planejar Retenção', desc: '130 clientes para contato semanal' }
    ];
    nextSteps.forEach((s, i) => {
        const x = 0.8 + i * 3.1;
        slide6.addShape(pptx.shapes.ROUNDED_RECTANGLE, {
            x: x, y: 2, w: 2.8, h: 1.8,
            fill: { color: '2E4053' }, rectRadius: 0.1
        });
        slide6.addShape(pptx.shapes.OVAL, {
            x: x + 1.1, y: 2.2, w: 0.6, h: 0.6,
            fill: { color: '3498DB' }
        });
        slide6.addText(s.num, { x: x + 1.1, y: 2.25, w: 0.6, h: 0.5, fontSize: 18, bold: true, color: 'FFFFFF', align: 'center' });
        slide6.addText(s.title, { x: x + 0.1, y: 2.9, w: 2.6, h: 0.4, fontSize: 14, bold: true, color: 'FFFFFF', align: 'center' });
        slide6.addText(s.desc, { x: x + 0.1, y: 3.3, w: 2.6, h: 0.4, fontSize: 11, color: 'AAB7B8', align: 'center' });
    });

    slide6.addShape(pptx.shapes.ROUNDED_RECTANGLE, {
        x: 2.5, y: 4.3, w: 5, h: 0.7,
        fill: { color: '3498DB' }, rectRadius: 0.1
    });
    slide6.addText('Reduzir Churn, Aumentar Retenção', {
        x: 2.5, y: 4.35, w: 5, h: 0.6,
        fontSize: 18, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle'
    });

    // Salvar
    const outputPath = path.join(__dirname, 'Churn_Prediction_Presentation.pptx');
    await pptx.writeFile({ fileName: outputPath });
    console.log(`✅ Apresentação criada: ${outputPath}`);
}

createPresentation().catch(err => {
    console.error('Erro ao criar apresentação:', err);
    process.exit(1);
});
