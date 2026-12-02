/**
 * Registro Declarativo de Widgets Especializados por Vertical de Belleza.
 * Fuente Única de Verdad: SPEC.md (REQ-12, TASK-38, DEC-FE-03, manifests JSON 2020-12).
 */

export interface WidgetField {
  id: string;
  label: string;
  type: "select" | "chips" | "slider" | "checkbox_group";
  options?: Array<{ label: string; value: string }>;
  required: boolean;
  min?: number;
  max?: number;
}

export interface VerticalWidgetConfig {
  verticalCode: string;
  title: string;
  fields: WidgetField[];
}

export const VERTICAL_WIDGET_CONFIGS: Record<string, VerticalWidgetConfig> = {
  NAIL_STUDIO: {
    verticalCode: "NAIL_STUDIO",
    title: "Personalización de Uñas y Nail Art",
    fields: [
      {
        id: "nail_shape",
        label: "Forma de la Uña",
        type: "chips",
        required: true,
        options: [
          { label: "Almendra", value: "ALMOND" },
          { label: "Coffin / Ballerina", value: "COFFIN" },
          { label: "Cuadrada", value: "SQUARE" },
          { label: "Redonda", value: "ROUND" },
          { label: "Stiletto", value: "STILETTO" },
        ],
      },
      {
        id: "nail_length",
        label: "Largo",
        type: "select",
        required: true,
        options: [
          { label: "Natural / Corto (#1)", value: "SHORT" },
          { label: "Medio (#2 - #3)", value: "MEDIUM" },
          { label: "Largo (#4 - #5)", value: "LONG" },
          { label: "Extra Largo (#6+)", value: "XL" },
        ],
      },
      {
        id: "nail_art_tier",
        label: "Nivel de Nail Art",
        type: "select",
        required: true,
        options: [
          { label: "Sin Diseño / Esmaltado Liso", value: "NONE" },
          { label: "Básico (1-2 uñas acento)", value: "BASIC" },
          { label: "Avanzado (Mano alzada en todas)", value: "ADVANCED" },
          { label: "Editorial / 3D Charms", value: "EDITORIAL" },
        ],
      },
    ],
  },
  BROW_STUDIO: {
    verticalCode: "BROW_STUDIO",
    title: "Diseño y Visagismo de Cejas",
    fields: [
      {
        id: "brow_technique",
        label: "Técnica Deseada",
        type: "chips",
        required: true,
        options: [
          { label: "Diseño y Depilación con Hilo", value: "THREADING" },
          { label: "Laminado de Cejas", value: "LAMINATION" },
          { label: "Tinte con Henna", value: "HENNA" },
          { label: "Microblanding Efecto Polvo", value: "POWDER_BROWS" },
        ],
      },
    ],
  },
  LASH_STUDIO: {
    verticalCode: "LASH_STUDIO",
    title: "Extensiones y Lifting de Pestañas",
    fields: [
      {
        id: "lash_volume",
        label: "Volumen / Efecto",
        type: "chips",
        required: true,
        options: [
          { label: "Lifting + Tinte (Pestaña Natural)", value: "LIFTING" },
          { label: "Clásicas (Pelo a Pelo 1:1)", value: "CLASSIC" },
          { label: "Efecto Híbrido / Wet", value: "HYBRID" },
          { label: "Volumen Ruso", value: "RUSSIAN_VOLUME" },
          { label: "Mega Volumen", value: "MEGA_VOLUME" },
        ],
      },
      {
        id: "lash_curvature",
        label: "Curvatura Recomendada",
        type: "select",
        required: true,
        options: [
          { label: "Curva C (Efecto Natural)", value: "C" },
          { label: "Curva CC (Elevación Media)", value: "CC" },
          { label: "Curva D (Efecto Máscara Dramático)", value: "D" },
          { label: "Curva M / L (Ojos Rasgados / Foxy)", value: "M" },
        ],
      },
    ],
  },
  HAIR_STUDIO: {
    verticalCode: "HAIR_STUDIO",
    title: "Colorimetría y Estilismo Capilar",
    fields: [
      {
        id: "hair_length",
        label: "Largo Actual del Cabello",
        type: "select",
        required: true,
        options: [
          { label: "Corto (Sobre hombros)", value: "SHORT" },
          { label: "Medio (Hasta axilas)", value: "MEDIUM" },
          { label: "Largo (A la cintura)", value: "LONG" },
          { label: "Abundante / Extra Largo", value: "EXTRA_LONG" },
        ],
      },
    ],
  },
  BARBER_STUDIO: {
    verticalCode: "BARBER_STUDIO",
    title: "Corte y Cuidado de Barba",
    fields: [
      {
        id: "fade_type",
        label: "Tipo de Degradado",
        type: "chips",
        required: true,
        options: [
          { label: "Low Fade", value: "LOW" },
          { label: "Mid Fade", value: "MID" },
          { label: "High Fade / Skin", value: "HIGH" },
          { label: "Corte Clásico a Tijera", value: "SCISSOR" },
        ],
      },
    ],
  },
  SKIN_STUDIO: {
    verticalCode: "SKIN_STUDIO",
    title: "Valoración Facial Cosmetológica (No Médica)",
    fields: [
      {
        id: "skin_type",
        label: "Tipo de Piel Percibido",
        type: "select",
        required: true,
        options: [
          { label: "Piel Seca / Deshidratada", value: "DRY" },
          { label: "Piel Mixta", value: "COMBINATION" },
          { label: "Piel Grasa", value: "OILY" },
          { label: "Piel Sensible / Reactiva", value: "SENSITIVE" },
        ],
      },
      {
        id: "contraindications",
        label: "Condiciones Especiales (Poka-Yoke)",
        type: "checkbox_group",
        required: false,
        options: [
          { label: "Uso de Retinoides / Ácido Glicólico en los últimos 7 días", value: "RETINOIDS" },
          { label: "Tratamiento con Roaccutan / Isotretinoína en los últimos 6 meses", value: "ISOTRETINOIN" },
          { label: "Embarazo o Lactancia", value: "PREGNANCY" },
        ],
      },
    ],
  },
};
