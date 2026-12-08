const bookingForm = document.getElementById('booking-form');
const room = document.getElementById('room');
const checkIn = document.getElementById('check-in');
const checkOut = document.getElementById('check-out');
const bookingResult = document.getElementById('booking-result');
const millisecondsPerDay = 86_400_000;
const today = new Date();
const localDate = new Date(Date.UTC(today.getFullYear(), today.getMonth(), today.getDate()));

checkIn.min = localDate.toISOString().slice(0, 10);

function updateCheckoutMinimum() {
  const chosenCheckIn = checkIn.valueAsNumber || localDate.getTime();
  checkOut.min = new Date(chosenCheckIn + millisecondsPerDay).toISOString().slice(0, 10);
}

updateCheckoutMinimum();
checkIn.addEventListener('input', updateCheckoutMinimum);

for (const roomLink of document.querySelectorAll('[data-room]')) {
  roomLink.addEventListener('click', () => {
    room.value = roomLink.dataset.room;
    bookingResult.textContent = '';
  });
}

bookingForm.addEventListener('input', () => {
  bookingResult.textContent = '';
});

bookingForm.addEventListener('submit', (event) => {
  event.preventDefault();
  const nights = (checkOut.valueAsNumber - checkIn.valueAsNumber) / millisecondsPerDay;
  const dateLabel = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeZone: 'UTC' });
  const stay = dateLabel.formatRange(checkIn.valueAsDate, checkOut.valueAsDate);
  bookingResult.textContent = `Sample booking · ${room.value} · ${stay} · ${nights} ${nights === 1 ? 'night' : 'nights'}. No reservation was sent.`;
});

document.getElementById('preview-booking').disabled = false;
