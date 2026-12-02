document.addEventListener('DOMContentLoaded', function () {

        const toggle = document.getElementById('myToggle');
        const workoutSection = document.getElementById('workout-section');
        const mealSection = document.getElementById('meal-section');

        function updateSections() {

            if (toggle.checked) {
                workoutSection.hidden = true;
                mealSection.hidden = false;
            } else {
                workoutSection.hidden = false;
                mealSection.hidden = true;
            }

        }

        toggle.addEventListener('change', updateSections);

        updateSections();

    });