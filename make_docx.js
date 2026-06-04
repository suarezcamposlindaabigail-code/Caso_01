const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, HeadingLevel, BorderStyle, WidthType, ShadingType,
  VerticalAlign, LevelFormat, PageOrientation
} = require('docx');
const fs = require('fs');

const border = { style: BorderStyle.SINGLE, size: 1, color: "2E75B6" };
const borders = { top: border, bottom: border, left: border, right: border };
const noBorder = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const noBorders = { top: noBorder, bottom: noBorder, left: noBorder, right: noBorder };

function heading1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    children: [new TextRun({ text, font: "Arial", size: 32, bold: true, color: "1a3a5c" })],
    spacing: { before: 360, after: 180 },
  });
}

function heading2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    children: [new TextRun({ text, font: "Arial", size: 26, bold: true, color: "2e5f8a" })],
    spacing: { before: 240, after: 120 },
  });
}

function para(text, opts = {}) {
  return new Paragraph({
    children: [new TextRun({ text, font: "Arial", size: 22, ...opts })],
    spacing: { before: 60, after: 60 },
  });
}

function boldPara(text) {
  return para(text, { bold: true });
}

function italicPara(text) {
  return para(text, { italics: true, color: "555555" });
}

function divider() {
  return new Paragraph({
    border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "2e7d9e", space: 1 } },
    spacing: { before: 120, after: 120 },
    children: [],
  });
}

function makeConstraintTable(number, name, formula, description, variables) {
  const headerShading = { fill: "1a3a5c", type: ShadingType.CLEAR };
  const rowShading = { fill: "e8f4f8", type: ShadingType.CLEAR };
  const altShading = { fill: "f5faff", type: ShadingType.CLEAR };

  return new Table({
    width: { size: 9360, type: WidthType.DXA },
    columnWidths: [1200, 8160],
    margins: { top: 100, bottom: 200 },
    rows: [
      // Header row
      new TableRow({
        children: [
          new TableCell({
            borders,
            shading: headerShading,
            width: { size: 1200, type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 120, right: 120 },
            verticalAlign: VerticalAlign.CENTER,
            children: [new Paragraph({
              alignment: AlignmentType.CENTER,
              children: [new TextRun({ text: number, font: "Arial", size: 28, bold: true, color: "FFFFFF" })]
            })]
          }),
          new TableCell({
            borders,
            shading: headerShading,
            width: { size: 8160, type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 160, right: 120 },
            children: [new Paragraph({
              children: [new TextRun({ text: name, font: "Arial", size: 24, bold: true, color: "FFFFFF" })]
            })]
          }),
        ]
      }),
      // Formula row
      new TableRow({
        children: [
          new TableCell({
            borders,
            shading: rowShading,
            width: { size: 1200, type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 120, right: 120 },
            children: [new Paragraph({
              alignment: AlignmentType.CENTER,
              children: [new TextRun({ text: "Fórmula", font: "Arial", size: 20, bold: true, color: "2e5f8a" })]
            })]
          }),
          new TableCell({
            borders,
            shading: rowShading,
            width: { size: 8160, type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 160, right: 120 },
            children: [new Paragraph({
              children: [new TextRun({ text: formula, font: "Courier New", size: 22, color: "1a3a5c", bold: true })]
            })]
          }),
        ]
      }),
      // Description row
      new TableRow({
        children: [
          new TableCell({
            borders,
            shading: altShading,
            width: { size: 1200, type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 120, right: 120 },
            children: [new Paragraph({
              alignment: AlignmentType.CENTER,
              children: [new TextRun({ text: "Descripción", font: "Arial", size: 20, bold: true, color: "2e5f8a" })]
            })]
          }),
          new TableCell({
            borders,
            shading: altShading,
            width: { size: 8160, type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 160, right: 120 },
            children: [new Paragraph({
              children: [new TextRun({ text: description, font: "Arial", size: 22, color: "333333" })]
            })]
          }),
        ]
      }),
      // Variables row
      new TableRow({
        children: [
          new TableCell({
            borders,
            shading: { fill: "fff8e1", type: ShadingType.CLEAR },
            width: { size: 1200, type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 120, right: 120 },
            children: [new Paragraph({
              alignment: AlignmentType.CENTER,
              children: [new TextRun({ text: "Variables", font: "Arial", size: 20, bold: true, color: "b45309" })]
            })]
          }),
          new TableCell({
            borders,
            shading: { fill: "fff8e1", type: ShadingType.CLEAR },
            width: { size: 8160, type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 160, right: 120 },
            children: [new Paragraph({
              children: [new TextRun({ text: variables, font: "Arial", size: 20, italics: true, color: "555555" })]
            })]
          }),
        ]
      }),
    ]
  });
}

const constraints = [
  {
    number: "R1",
    name: "Makespan ≥ Tiempo de salida del último camión de despacho",
    formula: "T ≥ L_j     para todo j = 1, ..., S",
    description: "El makespan T debe ser mayor o igual al tiempo en que sale el último camión de salida (despacho). Esta restricción garantiza que T representa el tiempo total de operación del sistema.",
    variables: "T: makespan (variable continua). L_j: tiempo en que el camión de salida j abandona el muelle de despacho."
  },
  {
    number: "R2",
    name: "Balance de productos — todo lo que entra debe salir (por camión de entrada)",
    formula: "Σ_j x_ijk = r_ik     para todo i, k",
    description: "Todos los productos de tipo k que trae el camión de entrada i deben ser transferidos completamente a algún(os) camión(es) de salida. No se permite almacenamiento permanente.",
    variables: "x_ijk: unidades del producto k transferidas del camión entrada i al camión salida j (entero ≥ 0). r_ik: unidades del producto k en el camión entrada i (parámetro)."
  },
  {
    number: "R3",
    name: "Balance de productos — todo pedido debe satisfacerse (por camión de salida)",
    formula: "Σ_i x_ijk = s_jk     para todo j, k",
    description: "Cada camión de salida j debe recibir exactamente la cantidad requerida s_jk del producto k, proveniente de uno o varios camiones de entrada.",
    variables: "x_ijk: unidades del producto k transferidas del camión entrada i al camión salida j. s_jk: unidades del producto k requeridas por el camión salida j (parámetro)."
  },
  {
    number: "R4",
    name: "Activación de la variable de transferencia v_ij",
    formula: "x_ijk ≤ M · v_ij     para todo i, j, k",
    description: "Si al menos una unidad de algún producto k se transfiere del camión entrada i al camión salida j, entonces la variable binaria v_ij debe ser igual a 1. M es un número suficientemente grande (Big-M).",
    variables: "x_ijk: transferencia de productos. v_ij: variable binaria, 1 si hay algún producto transferido del camión i al camión j. M: constante Big-M."
  },
  {
    number: "R5",
    name: "Tiempo mínimo de descarga — camión de entrada",
    formula: "F_i ≥ c_i + Σ_k r_ik     para todo i",
    description: "Un camión de entrada no puede salir del muelle de recepción antes de descargar todos sus productos. El tiempo de descarga total es igual a la suma de unidades de todos sus productos (1 min/unidad).",
    variables: "F_i: tiempo de salida del camión entrada i. c_i: tiempo de llegada del camión entrada i al muelle. r_ik: unidades del producto k en el camión i."
  },
  {
    number: "R6",
    name: "Secuencia válida de camiones de entrada — j después de i",
    formula: "c_j ≥ F_i + D - M(1 - p_ij)     para todo i ≠ j",
    description: "Si el camión de entrada i precede al camión j (p_ij = 1), entonces j no puede llegar al muelle antes de que i salga más el tiempo de cambio D. Si p_ij = 0, la restricción se vuelve inactiva por el término M.",
    variables: "c_j: llegada del camión j al muelle. F_i: salida del camión i. D: tiempo de cambio entre camiones. p_ij: binaria, 1 si el camión i precede al camión j. M: Big-M."
  },
  {
    number: "R7",
    name: "Secuencia válida de camiones de entrada — i después de j",
    formula: "c_i ≥ F_j + D - M · p_ij     para todo i ≠ j",
    description: "Complemento de R6. Si p_ij = 0 (j precede a i), entonces el camión i no puede llegar antes de que j salga más el tiempo de cambio. Junto con R6, garantiza que los camiones de entrada se atienden en un orden definido sin superposición.",
    variables: "Mismas que R6 en sentido inverso."
  },
  {
    number: "R8",
    name: "Un camión de entrada no puede precederse a sí mismo",
    formula: "p_ii = 0     para todo i",
    description: "Restricción de coherencia lógica: ningún camión puede estar antes que sí mismo en la secuencia. Elimina soluciones trivialmente inválidas.",
    variables: "p_ii: variable binaria de auto-precedencia, forzada a cero."
  },
  {
    number: "R9",
    name: "Tiempo mínimo de carga — camión de salida",
    formula: "L_j ≥ d_j + Σ_k s_jk     para todo j",
    description: "Un camión de salida no puede abandonar el muelle de despacho antes de cargar todos sus productos requeridos. El tiempo de carga total es igual a la suma de unidades de todos los productos (1 min/unidad).",
    variables: "L_j: tiempo de salida del camión salida j. d_j: tiempo de llegada del camión salida j al muelle. s_jk: unidades del producto k requeridas por el camión j."
  },
  {
    number: "R10",
    name: "Secuencia válida de camiones de salida — j después de i",
    formula: "d_j ≥ L_i + D - M(1 - q_ij)     para todo i ≠ j",
    description: "Si el camión de salida i precede al camión j (q_ij = 1), entonces j no puede llegar al muelle antes de que i salga más el tiempo de cambio D. Análogo a R6 pero para el muelle de despacho.",
    variables: "d_j: llegada del camión salida j. L_i: salida del camión salida i. D: tiempo de cambio. q_ij: binaria, 1 si camión salida i precede a j. M: Big-M."
  },
  {
    number: "R11",
    name: "Secuencia válida de camiones de salida — i después de j",
    formula: "d_i ≥ L_j + D - M · q_ij     para todo i ≠ j",
    description: "Complemento de R10. Junto con R10, garantiza que los camiones de salida se atienden en un orden definido sin superposición en el muelle de despacho.",
    variables: "Mismas que R10 en sentido inverso."
  },
  {
    number: "R12",
    name: "Un camión de salida no puede precederse a sí mismo",
    formula: "q_ii = 0     para todo i",
    description: "Restricción de coherencia lógica para los camiones de salida: ningún camión puede estar antes que sí mismo en la secuencia de despacho.",
    variables: "q_ii: variable binaria de auto-precedencia para camiones de salida, forzada a cero."
  },
  {
    number: "R13",
    name: "Tiempo de salida vinculado a la llegada de productos al muelle de despacho",
    formula: "L_j ≥ c_i + V + Σ_k x_ijk - M(1 - v_ij)     para todo i, j",
    description: "Si el camión de entrada i transfiere productos al camión de salida j (v_ij = 1), entonces j no puede salir hasta que todos esos productos hayan llegado al muelle de despacho. Los productos llegan V minutos después de que c_i inicia más el tiempo de carga. Esta restricción conecta el muelle de recepción con el muelle de despacho, considerando el almacenamiento temporal.",
    variables: "L_j: salida del camión salida j. c_i: llegada del camión entrada i. V: tiempo de traslado interno. x_ijk: unidades transferidas. v_ij: binaria de transferencia. M: Big-M."
  },
];

const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: "Arial", color: "1a3a5c" },
        paragraph: { spacing: { before: 360, after: 180 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Arial", color: "2e5f8a" },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 1 } },
    ]
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1080, right: 1080, bottom: 1080, left: 1080 }
      }
    },
    children: [
      // Title
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 120 },
        children: [new TextRun({ text: "Universidad de Costa Rica", font: "Arial", size: 22, color: "666666" })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 120 },
        children: [new TextRun({ text: "Carrera de Ingeniería Industrial", font: "Arial", size: 22, color: "666666" })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 120, after: 240 },
        children: [new TextRun({ text: "Restricciones del Modelo MIP — Cross-Docking con Almacenamiento Temporal", font: "Arial", size: 32, bold: true, color: "1a3a5c" })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 60 },
        children: [new TextRun({ text: "Caso: Programación Entera Mixta (MIP) | I Semestre 2026", font: "Arial", size: 22, italics: true, color: "555555" })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 60 },
        children: [new TextRun({ text: "Basado en: Yu & Egbelu (2008). European Journal of Operational Research, 184(1), 377–396.", font: "Arial", size: 20, italics: true, color: "777777" })]
      }),
      divider(),

      // Objetivo
      heading1("Función Objetivo"),
      para("Se minimiza el tiempo total de operación (makespan T ) del sistema cross-docking:"),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 120, after: 120 },
        children: [new TextRun({ text: "min  T", font: "Courier New", size: 28, bold: true, color: "1a3a5c" })]
      }),
      para("Donde T es el tiempo transcurrido desde que el primer producto del primer camión de entrada es descargado hasta que el último producto del último camión de salida es cargado."),
      divider(),

      // Restricciones
      heading1("Restricciones del Modelo"),
      para("El modelo contiene 13 restricciones que garantizan la factibilidad, la secuenciación correcta de los camiones y la coherencia entre los tiempos de recepción y despacho."),
      new Paragraph({ spacing: { before: 120, after: 120 }, children: [] }),

      // Grupo 1
      heading2("Grupo 1: Makespan"),
      ...constraints.slice(0, 1).flatMap(c => [
        makeConstraintTable(c.number, c.name, c.formula, c.description, c.variables),
        new Paragraph({ spacing: { before: 160, after: 80 }, children: [] }),
      ]),

      // Grupo 2
      heading2("Grupo 2: Balance de Productos"),
      ...constraints.slice(1, 4).flatMap(c => [
        makeConstraintTable(c.number, c.name, c.formula, c.description, c.variables),
        new Paragraph({ spacing: { before: 160, after: 80 }, children: [] }),
      ]),

      // Grupo 3
      heading2("Grupo 3: Tiempos de Operación en Muelles"),
      ...constraints.slice(4, 6).flatMap(c => [
        makeConstraintTable(c.number, c.name, c.formula, c.description, c.variables),
        new Paragraph({ spacing: { before: 160, after: 80 }, children: [] }),
      ]),

      // Grupo 4
      heading2("Grupo 4: Secuenciación de Camiones de Entrada"),
      ...constraints.slice(5, 8).flatMap(c => [
        makeConstraintTable(c.number, c.name, c.formula, c.description, c.variables),
        new Paragraph({ spacing: { before: 160, after: 80 }, children: [] }),
      ]),

      // Grupo 5
      heading2("Grupo 5: Tiempos de Carga y Secuenciación de Camiones de Salida"),
      ...constraints.slice(8, 13).flatMap(c => [
        makeConstraintTable(c.number, c.name, c.formula, c.description, c.variables),
        new Paragraph({ spacing: { before: 160, after: 80 }, children: [] }),
      ]),

      divider(),

      // Tamaño del modelo
      heading1("Tamaño del Modelo"),
      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [5000, 4360],
        rows: [
          new TableRow({ children: [
            new TableCell({ borders, shading: { fill: "1a3a5c", type: ShadingType.CLEAR }, width: { size: 5000, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 },
              children: [new Paragraph({ children: [new TextRun({ text: "Componente", font: "Arial", size: 22, bold: true, color: "FFFFFF" })] })] }),
            new TableCell({ borders, shading: { fill: "1a3a5c", type: ShadingType.CLEAR }, width: { size: 4360, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 },
              children: [new Paragraph({ children: [new TextRun({ text: "Cantidad", font: "Arial", size: 22, bold: true, color: "FFFFFF" })] })] }),
          ]}),
          ...[ 
            ["Variables continuas", "2(R + S) + 1"],
            ["Variables enteras no binarias", "R · S · N"],
            ["Variables binarias", "3 · R · S"],
            ["Total de variables", "RS(N+3) + 2(R+S) + 1"],
            ["Restricciones de igualdad", "(R+S)(N+1) + RSN"],
            ["Restricciones de desigualdad", "2(R²+S²) + R(S−1)"],
            ["Total de restricciones", "2(R²+S²) + R(S+N) + S(RN+N+1)"],
          ].map(([comp, qty], idx) => new TableRow({ children: [
            new TableCell({ borders, shading: { fill: idx % 2 === 0 ? "e8f4f8" : "f5faff", type: ShadingType.CLEAR }, width: { size: 5000, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 },
              children: [new Paragraph({ children: [new TextRun({ text: comp, font: "Arial", size: 22, bold: comp.startsWith("Total") })] })] }),
            new TableCell({ borders, shading: { fill: idx % 2 === 0 ? "e8f4f8" : "f5faff", type: ShadingType.CLEAR }, width: { size: 4360, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 },
              children: [new Paragraph({ children: [new TextRun({ text: qty, font: "Courier New", size: 22, bold: comp.startsWith("Total") })] })] }),
          ]}))
        ]
      }),
      new Paragraph({ spacing: { before: 120, after: 60 }, children: [] }),
      para("Para la instancia TS5 (R=5, S=3, N=8):"),
      para("  • Total variables: 5·3·(8+3) + 2·(5+3) + 1 = 182 variables", { color: "1a3a5c" }),
      para("  • Total restricciones: 2·(25+9) + 5·(3+8) + 3·(5·8+8+1) = 68 + 55 + 129 = 252 restricciones", { color: "1a3a5c" }),
      divider(),

      // Resultado TS5
      heading1("Resultado para la Instancia TS5"),
      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [3500, 5860],
        rows: [
          new TableRow({ children: [
            new TableCell({ borders, shading: { fill: "1a3a5c", type: ShadingType.CLEAR }, width: { size: 3500, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 },
              children: [new Paragraph({ children: [new TextRun({ text: "Métrica", font: "Arial", size: 22, bold: true, color: "FFFFFF" })] })] }),
            new TableCell({ borders, shading: { fill: "1a3a5c", type: ShadingType.CLEAR }, width: { size: 5860, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 },
              children: [new Paragraph({ children: [new TextRun({ text: "Valor", font: "Arial", size: 22, bold: true, color: "FFFFFF" })] })] }),
          ]}),
          ...[ 
            ["Makespan Óptimo", "1,675 minutos"],
            ["Método", "Enumeración completa (720 combinaciones)"],
            ["Secuencia de entrada", "2 → 3 → 5 → 1 → 4"],
            ["Secuencia de salida", "3 → 1 → 2"],
            ["D (tiempo cambio de camión)", "10 minutos"],
            ["V (tiempo traslado interno)", "5 minutos"],
          ].map(([m, v], idx) => new TableRow({ children: [
            new TableCell({ borders, shading: { fill: idx % 2 === 0 ? "e8f4f8" : "f5faff", type: ShadingType.CLEAR }, width: { size: 3500, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 },
              children: [new Paragraph({ children: [new TextRun({ text: m, font: "Arial", size: 22, bold: true })] })] }),
            new TableCell({ borders, shading: { fill: idx % 2 === 0 ? "e8f4f8" : "f5faff", type: ShadingType.CLEAR }, width: { size: 5860, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 },
              children: [new Paragraph({ children: [new TextRun({ text: v, font: "Arial", size: 22, color: m.includes("Makespan") ? "1a5c2e" : "333333", bold: m.includes("Makespan") })] })] }),
          ]}))
        ]
      }),
    ]
  }]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync('/mnt/user-data/outputs/Restricciones_MIP_CrossDocking.docx', buffer);
  console.log('Documento generado exitosamente.');
});
