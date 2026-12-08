const $ = (id) => document.getElementById(id);
const moistureInput = $('moisture');
const rainInput = $('rain');
const temperatureInput = $('temperature');
const areaInput = $('area');

function makePlan(moisture, rain, temperature) {
  if (rain >= 60) return { title: 'Wait for the rain', copy: 'Rain is likely soon. Recheck the soil after the weather passes.', mm: 0, timing: 'Recheck tomorrow' };
  if (moisture >= 55) return { title: 'No watering needed', copy: 'Soil moisture is already healthy. Check again before your next watering.', mm: 0, timing: 'Recheck tomorrow' };
  const mm = (moisture < 20 ? 18 : 14) + (temperature >= 32 ? 2 : 0);
  return { title: 'Water today', copy: 'Soil is on the dry side and little rain is expected. Consider a light watering, then check the soil again.', mm, timing: 'Early morning' };
}

function updatePlan() {
  const moisture = Number(moistureInput.value);
  const rain = Number(rainInput.value);
  const temperature = Number(temperatureInput.value);
  const area = Number(areaInput.value);
  const plan = makePlan(moisture, rain, temperature);
  $('moisture-value').textContent = moisture;
  $('moisture-output').textContent = `${moisture}%`;
  $('moisture-meter').style.width = `${moisture}%`;
  $('moisture-caption').textContent = moisture < 35 ? 'Below your target range' : moisture < 55 ? 'In a comfortable range' : 'Well watered';
  $('temperature-value').textContent = temperature;
  $('rain-value').textContent = rain;
  $('plan-title').textContent = plan.title;
  $('plan-copy').textContent = plan.copy;
  $('water-mm').textContent = plan.mm;
  $('water-litres').textContent = Math.round(plan.mm * area * 10);
  $('plan-timing').textContent = plan.timing;
}

moistureInput.addEventListener('input', () => {
  $('moisture-output').textContent = `${moistureInput.value}%`;
});
$('planner').addEventListener('submit', (event) => {
  event.preventDefault();
  updatePlan();
});
$('today').textContent = new Intl.DateTimeFormat(undefined, { day: 'numeric', month: 'short', year: 'numeric' }).format(new Date());

console.assert(makePlan(10, 0, 29).mm === 18, 'Very dry soil should get the demo base amount.');
console.assert(makePlan(30, 70, 30).mm === 0, 'Likely rain should postpone irrigation.');
console.assert(makePlan(60, 0, 29).mm === 0, 'Moist soil should not get an irrigation suggestion.');
