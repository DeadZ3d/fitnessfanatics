document.addEventListener('DOMContentLoaded', function () {

    const toggle = document.getElementById('myToggle');
    const workoutSection = document.getElementById('workout-section');
    const mealSection = document.getElementById('meal-section');

    const workoutHistoryLink = document.getElementById('workout-history-link');
    const mealHistoryLink = document.getElementById('meal-history-link');

    function updateSections() {

        if (toggle.checked) {
            workoutSection.hidden = true;
            mealSection.hidden = false;

            workoutHistoryLink.hidden = true;
            mealHistoryLink.hidden = false;

        } else {
            workoutSection.hidden = false;
            mealSection.hidden = true;

            workoutHistoryLink.hidden = false;
            mealHistoryLink.hidden = true;
        }

    }

    toggle.addEventListener('change', updateSections);

    updateSections();

});