// The sliders on the model page. The model is linear: every feature is put on the same
// scale, multiplied by its coefficient and added up.
(function () {
    const whole = (value) => Math.round(value).toLocaleString('en-US');
    const TEXT = {
        log_gdp_per_capita: (value) => `$${whole(10 ** value)}`,
        log_population_density: (value) => (10 ** value < 10 ? (10 ** value).toFixed(1) : whole(10 ** value)),
        life_expectancy: (value) => `${value.toFixed(1)} years`,
        internet_users_pct: (value) => `${value.toFixed(1)}%`,
        urban_population_pct: (value) => `${value.toFixed(1)}%`,
    };

    function score({ intercept, features }, values) {
        const sum = features.reduce((total, { coefficient, mean, std }, i) => total + (coefficient * (values[i] - mean)) / std, intercept);
        return Math.min(10, Math.max(0, sum)); // the survey's scale
    }

    function changeText(change, start) {
        if (Math.abs(change) < 0.005) return 'Move a slider to change the score.';
        return `${Math.abs(change).toFixed(2)} points ${change > 0 ? 'higher' : 'lower'} than ${start}.`;
    }

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.modelSliders = {
        // Puts the sliders at the values of the chosen country.
        start: (country, _reset, model) => model.starting_points[country].values,

        predict(model, country, ...values) {
            const { values: startValues, actual } = model.starting_points[country];
            const predicted = score(model, values);
            const isTypical = actual === null;
            return [
                predicted.toFixed(2),
                { width: `${predicted * 10}%` },
                changeText(predicted - score(model, startValues), isTypical ? 'for a typical country' : `the prediction for ${country}`),
                isTypical ? 'Typical means the middle value of each feature.' : `The actual score of ${country} is ${actual.toFixed(2)}.`,
                ...model.features.map(({ name }, i) => (TEXT[name] ?? whole)(values[i])),
            ];
        },
    };
})();
