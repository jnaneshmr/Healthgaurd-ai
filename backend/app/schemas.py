from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import List, Optional, Dict, Any

# Clinical disclaimer constant
DISCLAIMER = "Research prototype. Not a medical device. Not for clinical use."

class CardioInput(BaseModel):
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "age": 55.0,
                "sex": 1,
                "cp": 2,
                "trestbps": 130.0,
                "chol": 245.0,
                "fbs": 0,
                "restecg": 1,
                "thalach": 150.0,
                "exang": 0,
                "oldpeak": 1.2,
                "slope": 1,
                "ca": 0,
                "thal": 2
            }
        }
    )

    age: float = Field(..., ge=18.0, le=120.0, description="Patient age in years (clinical range: 18-120)")
    sex: int = Field(..., ge=0, le=1, description="Biological sex (0 = Female, 1 = Male)")
    cp: int = Field(..., ge=0, le=4, description="Chest pain type (0-4: typical angina, atypical angina, non-anginal pain, asymptomatic)")
    trestbps: float = Field(..., ge=50.0, le=250.0, description="Resting systolic blood pressure in mm Hg (clinical range: 50-250)")
    chol: float = Field(..., ge=50.0, le=600.0, description="Serum cholesterol in mg/dL (clinical range: 50-600)")
    fbs: int = Field(..., ge=0, le=1, description="Fasting blood sugar > 120 mg/dL (1 = True, 0 = False)")
    restecg: int = Field(..., ge=0, le=2, description="Resting ECG results (0 = Normal, 1 = ST-T abnormality, 2 = LV hypertrophy)")
    thalach: float = Field(..., ge=50.0, le=230.0, description="Maximum heart rate achieved in bpm (clinical range: 50-230)")
    exang: int = Field(..., ge=0, le=1, description="Exercise-induced angina (1 = Yes, 0 = No)")
    oldpeak: float = Field(..., ge=0.0, le=10.0, description="ST depression induced by exercise (clinical range: 0.0-10.0 mm)")
    slope: int = Field(..., ge=0, le=3, description="Slope of peak exercise ST segment (0-3: upsloping, flat, downsloping)")
    ca: int = Field(..., ge=0, le=4, description="Number of major vessels (0-4) colored by fluoroscopy")
    thal: int = Field(..., ge=0, le=7, description="Thalassemia defect type (0-7: 1-3 or 3=normal, 6=fixed, 7=reversible)")

    @field_validator("age")
    @classmethod
    def check_age(cls, v: float) -> float:
        if v < 18 or v > 120:
            raise ValueError("Age must be within adult clinical boundaries (18 to 120 years).")
        return v

    @field_validator("trestbps")
    @classmethod
    def check_trestbps(cls, v: float) -> float:
        if v < 50 or v > 250:
            raise ValueError("Resting systolic blood pressure must be within physiologically plausible limits (50 to 250 mm Hg).")
        return v

    @field_validator("chol")
    @classmethod
    def check_chol(cls, v: float) -> float:
        if v < 50 or v > 600:
            raise ValueError("Serum cholesterol must be within plausible laboratory limits (50 to 600 mg/dL).")
        return v

    @field_validator("thalach")
    @classmethod
    def check_thalach(cls, v: float) -> float:
        if v < 50 or v > 230:
            raise ValueError("Maximum heart rate must be within plausible clinical limits (50 to 230 bpm).")
        return v


class DiabetesInput(BaseModel):
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "HighBP": 1,
                "HighChol": 1,
                "CholCheck": 1,
                "BMI": 29.5,
                "Smoker": 0,
                "Stroke": 0,
                "HeartDiseaseorAttack": 0,
                "PhysActivity": 1,
                "Fruits": 1,
                "Veggies": 1,
                "HvyAlcoholConsump": 0,
                "AnyHealthcare": 1,
                "NoDocbcCost": 0,
                "GenHlth": 3,
                "MentHlth": 2.0,
                "PhysHlth": 4.0,
                "DiffWalk": 0,
                "Sex": 1,
                "Age": 9,
                "Education": 5,
                "Income": 6
            }
        }
    )

    HighBP: int = Field(..., ge=0, le=1, description="Diagnosed with high blood pressure (0 = No, 1 = Yes)")
    HighChol: int = Field(..., ge=0, le=1, description="Diagnosed with high cholesterol (0 = No, 1 = Yes)")
    CholCheck: int = Field(default=1, ge=0, le=1, description="Cholesterol checked within past 5 years (0 = No, 1 = Yes)")
    BMI: float = Field(..., ge=10.0, le=70.0, description="Body Mass Index in kg/m^2 (clinical range: 10.0-70.0)")
    Smoker: int = Field(..., ge=0, le=1, description="Smoked at least 100 cigarettes in lifetime (0 = No, 1 = Yes)")
    Stroke: int = Field(default=0, ge=0, le=1, description="Ever diagnosed with a stroke (0 = No, 1 = Yes)")
    HeartDiseaseorAttack: int = Field(default=0, ge=0, le=1, description="Coronary heart disease or myocardial infarction (0 = No, 1 = Yes)")
    PhysActivity: int = Field(default=1, ge=0, le=1, description="Physical activity in past 30 days excluding work (0 = No, 1 = Yes)")
    Fruits: int = Field(default=1, ge=0, le=1, description="Consume fruit 1 or more times per day (0 = No, 1 = Yes)")
    Veggies: int = Field(default=1, ge=0, le=1, description="Consume vegetables 1 or more times per day (0 = No, 1 = Yes)")
    HvyAlcoholConsump: int = Field(default=0, ge=0, le=1, description="Heavy alcohol consumption (0 = No, 1 = Yes)")
    AnyHealthcare: int = Field(default=1, ge=0, le=1, description="Any health insurance coverage (0 = No, 1 = Yes)")
    NoDocbcCost: int = Field(default=0, ge=0, le=1, description="Could not see doctor due to cost in past 12 months (0 = No, 1 = Yes)")
    GenHlth: int = Field(..., ge=1, le=5, description="General health rating: 1=Excellent, 2=Very Good, 3=Good, 4=Fair, 5=Poor")
    MentHlth: float = Field(default=0.0, ge=0.0, le=30.0, description="Days of poor mental health in past 30 days (0-30)")
    PhysHlth: float = Field(default=0.0, ge=0.0, le=30.0, description="Days of physical illness/injury in past 30 days (0-30)")
    DiffWalk: int = Field(default=0, ge=0, le=1, description="Serious difficulty walking or climbing stairs (0 = No, 1 = Yes)")
    Sex: int = Field(..., ge=0, le=1, description="Biological sex (0 = Female, 1 = Male)")
    Age: int = Field(..., ge=1, le=13, description="BRFSS Age category: 1=18-24, 2=25-29, ..., 9=60-64, ..., 13=80+")
    Education: int = Field(default=4, ge=1, le=6, description="Education level scale 1-6 (1=Never/kindergarten, 6=College 4+ yrs)")
    Income: int = Field(default=5, ge=1, le=8, description="Household income level scale 1-8 (1=<$10k, 8=>=$75k)")

    @field_validator("BMI")
    @classmethod
    def check_bmi(cls, v: float) -> float:
        if v < 10.0 or v > 70.0:
            raise ValueError("BMI must be within plausible human physiological boundaries (10.0 to 70.0 kg/m^2).")
        return v

    @field_validator("GenHlth")
    @classmethod
    def check_gen_hlth(cls, v: int) -> int:
        if v < 1 or v > 5:
            raise ValueError("General health scale must be an integer between 1 (Excellent) and 5 (Poor).")
        return v

    @field_validator("MentHlth", "PhysHlth")
    @classmethod
    def check_days(cls, v: float) -> float:
        if v < 0.0 or v > 30.0:
            raise ValueError("Days of poor health in the past month must be between 0 and 30.")
        return v

    @field_validator("Age")
    @classmethod
    def check_age_cat(cls, v: int) -> int:
        if v < 1 or v > 13:
            raise ValueError("BRFSS Age category must be an integer between 1 (18-24) and 13 (80+).")
        return v


class PredictionResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    module: str = Field(..., description="Module evaluated ('cardio' or 'diabetes')")
    risk_score: float = Field(..., description="Estimated probability of risk (0.0 to 1.0)")
    risk_percent: float = Field(..., description="Estimated risk percentage (0.0% to 100.0%)")
    risk_label: str = Field(..., description="Categorical risk stratification: 'High Risk' or 'Low Risk'")
    model_version: str = Field(..., description="Version of the model pipeline deployed")
    timestamp: str = Field(..., description="ISO 8601 UTC timestamp of inference")
    disclaimer: str = Field(default=DISCLAIMER, description="Mandatory medical research disclaimer")


class FeatureContribution(BaseModel):
    feature: str = Field(..., description="Feature identifier")
    value: Any = Field(..., description="Observed patient value")
    contribution: float = Field(..., description="Directional impact value (positive increases risk)")
    direction: str = Field(..., description="'increases_risk' or 'decreases_risk'")
    clinical_meaning: Optional[str] = Field(None, description="Clinical contextual interpretation")


class ExplanationResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    module: str
    risk_score: float
    risk_label: str
    method: str
    base_value: Optional[float] = None
    top_features: List[FeatureContribution]
    disclaimer: str = DISCLAIMER


class GlobalExplanationResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    module: str
    method: str
    summary: str
    global_top_features: List[str]
    agreement: Optional[Dict[str, Any]] = None
    disclaimer: str = DISCLAIMER


class HealthResponse(BaseModel):
    status: str
    models_loaded: List[str]
    models_status: Dict[str, bool]
    database: str
    version: str
    timestamp: str
    disclaimer: str = DISCLAIMER


class ModelCardInfo(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    name: str
    model_type: str
    version: str
    dataset: str
    training_samples: int
    test_samples: int
    features: Dict[str, List[str]]
    cv_score_metric: str
    best_cv_score: float
    best_params: Dict[str, Any]
    test_metrics: Dict[str, Any]
    validation_checks: Optional[Dict[str, Any]] = None
    clinical_relevance: str
    limitations: str


class ModelsRegistryResponse(BaseModel):
    disclaimer: str = DISCLAIMER
    models: Dict[str, ModelCardInfo]
