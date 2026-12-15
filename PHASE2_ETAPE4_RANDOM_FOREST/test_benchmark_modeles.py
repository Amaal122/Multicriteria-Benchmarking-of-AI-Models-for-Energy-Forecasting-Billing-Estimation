import unittest

import numpy as np

from benchmark_modeles import fitted_model_complexity, make_models


class ModelFamilyTests(unittest.TestCase):
    def test_statistical_and_neural_models_fit_and_report_complexity(self):
        rng = np.random.default_rng(42)
        features = rng.normal(size=(64, 5))
        target = features[:, 0] * 0.7 - features[:, 1] * 0.2
        models = make_models()

        self.assertIn("Ridge", models)
        self.assertIn("MLP", models)
        for name in ("Ridge", "MLP"):
            model = models[name]
            if name == "MLP":
                model.set_params(
                    mlpregressor__hidden_layer_sizes=(8,),
                    mlpregressor__max_iter=5,
                    mlpregressor__early_stopping=False,
                )
            model.fit(features, target)
            self.assertEqual(model.predict(features).shape, target.shape)
            self.assertGreater(
                fitted_model_complexity(name, model)["parametres_appris_proxy"], 0
            )


if __name__ == "__main__":
    unittest.main()
