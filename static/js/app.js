document.querySelectorAll('form[onsubmit]').forEach(form=>form.addEventListener('submit',event=>{if(!confirm('Are you sure?')) event.preventDefault();}));
