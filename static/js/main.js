function animateValue(id, start, end, duration) {
    let range = end - start;
    let current = start;
    let increment = end > start ? 1 : -1;
    let stepTime = Math.abs(Math.floor(duration / range));
    let obj = document.getElementById(id);

    let timer = setInterval(function () {
        current += increment;
        obj.innerHTML = current + (id === "positiveSentiment" ? "%" : "");
        if (current == end) {
            clearInterval(timer);
        }
    }, stepTime);
}

window.onload = function () {
    animateValue("totalComplaints", 0, 1280, 2000);
    animateValue("activePetitions", 0, 342, 2000);
    animateValue("positiveSentiment", 0, 42, 2000);
    animateValue("regionsCovered", 0, 28, 2000);
};