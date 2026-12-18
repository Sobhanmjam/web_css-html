console.log("inbox.js loaded");

document.addEventListener('DOMContentLoaded', function () {

  // Use buttons to toggle between views
  document.querySelector('#inbox').addEventListener('click', () => load_mailbox('inbox'));
  document.querySelector('#sent').addEventListener('click', () => load_mailbox('sent'));
  document.querySelector('#archived').addEventListener('click', () => load_mailbox('archive'));
  document.querySelector('#compose').addEventListener('click', compose_email);
  document.querySelector('#compose-form').addEventListener('submit', send_email)

  // By default, load the inbox
  load_mailbox('inbox');
});

function compose_email() {

  // Show compose view and hide other views
  document.querySelector('#emails-view').style.display = 'none';
  document.querySelector('#compose-view').style.display = 'block';

  // Clear out composition fields
  document.querySelector('#compose-recipients').value = '';
  document.querySelector('#compose-subject').value = '';
  document.querySelector('#compose-body').value = '';
}

function load_mailbox(mailbox) {

  console.log("load_mailbox is running", mailbox);

  // Show the mailbox and hide other views
  document.querySelector('#emails-view').style.display = 'block';
  document.querySelector('#compose-view').style.display = 'none';

  // Show the mailbox name
  document.querySelector('#emails-view').innerHTML = `<h3>${mailbox.charAt(0).toUpperCase() + mailbox.slice(1)}</h3>`;
  fetch(`/emails/${mailbox}`)

    .then(response => response.json())
    .then(emails => {
      console.log("Mailbox:", mailbox);
      console.log("Emails:", emails);
      console.log("Emails recevied:", emails);

      emails.forEach(email => {


        const div = document.createElement('div');
        div.style.cursor = 'pointer';
        div.style.backgroundColor = email.read ? '#d1d5db' : '#ffffff';
        div.style.color = '#111827';
        div.style.fontWeight = email.read ? 'normal' : 'bold';
        div.style.padding = '10px';
        div.style.margin = '5px';


        if (mailbox === 'inbox') {
          div.innerHTML = email.sender;
        } else {
          div.innerHTML = email.recipients[0]
        }
        div.innerHTML += `- ${email.subject} - ${email.timestamp}`
        document.querySelector('#emails-view').append(div);
        div.dataset.emailId = email.id;
        div.addEventListener('click', () => {
          fetch(`/emails/${div.dataset.emailId}`)
            .then(response => response.json())
            .then(email => {
              console.log("Email read status:", email.read);
              if (!email.read) {
                fetch(`/emails/${email.id}`, {
                  method: 'PUT',
                  body: JSON.stringify({
                    read: true
                  })
                }).then(() => {
                  console.log(`Email with ID ${email.id} marked as read.`);
                });
              }
              console.log("current mailbox:", mailbox);



              document.querySelector('#emails-view').innerHTML = `
          <h3>${email.subject}</h3>
          <button id="reply-button">Reply</button>
          ${mailbox.toLowerCase() === 'sent' ? '' :
                  mailbox.toLowerCase() === 'archive'
                    ? '<button id="archive-button">Unarchive</button>' : '<button id="archive-button">Archive</button>'
                }
          <p>form: ${email.sender}</p>
          <p>to: ${email.recipients.join(', ')}</p>
          <p>${email.timestamp}</P>
          <hr>
          <p>${email.body}</P>`

              document.querySelector('#reply-button').addEventListener('click', () => {
                compose_email();
                document.querySelector('#compose-recipients').value = email.sender;
                document.querySelector('#compose-subject').value = email.subject.startsWith('Re: ') ? email.subject : `Re: ${email.subject}`;
                document.querySelector('#compose-body').value = `On ${email.timestamp},
          ${email.sender} wrote:\n${email.body}`

              })

              const archiveButton = document.querySelector('#archive-button');

              if (archiveButton) {
                archiveButton.addEventListener('click', () => {
                  fetch(`/emails/${email.id}`, {
                    method: 'PUT',
                    body: JSON.stringify({
                      archived: mailbox.toLowerCase() !== 'archive'
                    })
                  })
                    .then(() => {
                      load_mailbox('inbox');
                    });

                });
              }
            
              console.log(email.subject);
            });
           
        });
      });
    });
}

function send_email(event) {
          event.preventDefault();
          const recipients = document.querySelector('#compose-recipients').value;
          const subject = document.querySelector('#compose-subject').value;
          const body = document.querySelector('#compose-body').value;
          fetch('/emails', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({
              recipients: recipients,
              subject: subject,
              body: body
            }),
          })
            .then(response => {
              return response.json();
            })
            .then(result => {
              if (result.error) {
                alert(result.error);
              }
              else {
                compose_email();
                load_mailbox('sent');
              }
            });
}