"""Transformaciones de confianza incluidas en los artefactos locales."""
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.utils.validation import check_is_fitted


class ExigirEntradasCompletas(TransformerMixin, BaseEstimator):
    """Rechaza ausencias, infinitos y dimensiones distintas; nunca los imputa."""

    @staticmethod
    def _matriz(X):
        values = np.asarray(X, dtype=float)
        if values.ndim != 2 or values.shape[1] == 0 or not np.isfinite(values).all():
            raise ValueError("Este perfil requiere todas sus entradas finitas; no admite imputación ni indicadores de ausencia.")
        return values

    def fit(self, X, y=None):
        self.n_features_in_ = self._matriz(X).shape[1]
        return self

    def transform(self, X):
        check_is_fitted(self, "n_features_in_")
        values = self._matriz(X)
        if values.shape[1] != self.n_features_in_:
            raise ValueError("Número de entradas distinto del perfil completo entrenado.")
        return values
