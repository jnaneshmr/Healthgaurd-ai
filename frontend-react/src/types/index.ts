export interface CardioInput {
  age: number;
  sex: number;
  cp: number;
  trestbps: number;
  chol: number;
  fbs: number;
  restecg: number;
  thalach: number;
  exang: number;
  oldpeak: number;
  slope: number;
  ca: number;
  thal: number;
}

export interface DiabetesInput {
  HighBP: number;
  HighChol: number;
  CholCheck: number;
  BMI: number;
  Smoker: number;
  Stroke: number;
  HeartDiseaseorAttack: number;
  PhysActivity: number;
  Fruits: number;
  Veggies: number;
  HvyAlcoholConsump: number;
  AnyHealthcare: number;
  NoDocbcCost: number;
  GenHlth: number;
  MentHlth: number;
  PhysHlth: number;
  DiffWalk: number;
  Sex: number;
  Age: number;
  Education: number;
  Income: number;
}

export interface PredictionResponse {
  module: string;
  model_name: string;
  model_version: string;
  risk_score: number;
  risk_percent: number;
  risk_label: "Low Risk" | "Moderate Risk" | "High Risk";
  timestamp: string;
  clinical_disclaimer: string;
}

export interface FeatureContribution {
  feature: string;
  value: number;
  contribution: number;
  direction: "increases_risk" | "decreases_risk";
  clinical_meaning: string;
}

export interface ExplanationResponse {
  module: string;
  method: string;
  base_value: number;
  prediction_score: number;
  risk_label: string;
  top_features: FeatureContribution[];
  lime_agreement?: {
    overlap_count: number;
    top_k: number;
    overlap_ratio: number;
    surrogate_score: number;
  };
}

export interface HealthStatus {
  status: string;
  models_loaded: string[];
  models_status: Record<string, boolean>;
  database: string;
  version: string;
  mode?: string;
  timestamp: string;
  disclaimer: string;
}
