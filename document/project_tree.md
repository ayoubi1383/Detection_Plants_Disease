# *plant-disease-detection/*

## *README.md*

## *.gitignore*

## *docker-compose.yml*

## *docs/*

### *proposal_v1.docx*

### *architecture.md*

### *api_contract.md*

### *class_labels.md*

### *limitations_and_blockers.md*

## *data/*

### *raw/*

- *plantvillage/color/*

	- *Apple___healthy/*

	- *Apple___Apple_scab/*

	- *Apple___Black_rot/*

	- *Apple___Cedar_apple_rust/*

	- *Tomato___*/*

	- *Potato___*/*

	- *Pepper,_bell___*/*

	- *Strawberry___*/*

- *unknown_samples/*

### *processed/*

- *train/*

- *val/*

- *test/*

### *metadata/images_metadata.csv*

## *ml/*

### *requirements.txt*

### *configs/config.yaml*

### *notebooks/*

- *01_dataset_exploration.ipynb*

- *02_data_preparation.ipynb*

- *03_model_evaluation.ipynb*

### *src/*

- *download_dataset.py*

- *select_classes.py*

- *prepare_data.py*

- *train.py*

- *evaluate.py*

- *gradcam.py*

- *export_model.py*

### *models/*

- *plant_model.keras*

- *class_names.json*

### *reports/*

- *metrics.json*

- *confusion_matrix.png*

- *robustness_tests/*

## *backend/*

### *requirements.txt*

### *Dockerfile*

### *.env.example*

### *app/*

- *main.py*

- *core/*

	- *config.py*

- *api/routes/*

	- *health.py*

	- *predict.py*

- *schemas/*

	- *prediction.py*

- *services/*

	- *image_validator.py*

	- *quality_checker.py*

	- *preprocessing.py*

	- *predictor.py*

	- *gradcam_service.py*

	- *damage_estimator.py*

	- *low_confidence.py*

	- *recommendation_service.py*

- *data/*

	- *recommendations.json*

	- *class_names.json*

### *tests/*

- *test_validator.py*

- *test_quality.py*

- *test_predict_api.py*

## *frontend/*

### *package.json*

### *vite.config.js*

### *tailwind.config.js*

### *index.html*

### *.env.example*

### *public/favicon.ico*

### *src/*

- *main.js*

- *App.vue*

- *router/index.js*

- *stores/*

	- *detectionStore.js*

- *services/*

	- *api.js*

- *composables/*

	- *useImageCheck.js*

- *utils/*

	- *constants.js*

	- *formatters.js*

- *assets/*

	- *styles/main.css*

	- *images/*

- *views/*

	- *HomeView.vue*

	- *DetectView.vue*

	- *AboutView.vue*

- *components/*

	- *layout/*

		- *AppHeader.vue*

		- *AppFooter.vue*

	- *upload/*

		- *ImageUploader.vue*

		- *ImagePreview.vue*

	- *result/*

		- *ResultCard.vue*

		- *QualityBadge.vue*

		- *ConfidenceMeter.vue*

		- *DamageOverlay.vue*

		- *DamageGauge.vue*

		- *RecommendationList.vue*

	- *feedback/*

		- *LowConfidenceAlert.vue*

		- *ErrorMessage.vue*

		- *LoadingSpinner.vue*

