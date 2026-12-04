# Maroush website forms

The contact form and the private dining form post to a small Google script. It saves every enquiry
in a Google Sheet and emails it to the right inbox:

| Form | Goes to |
|---|---|
| Contact form | hello@maroush.com |
| Contact form with the topic "Catering" | catering@maroush.com |
| Private dining form | hello@maroush.com |
| A blind copy of every enquiry | maroush@thewonder.group |

The catering page uses Maroush's own Google Form, embedded on the page. The newsletter box goes to Mailchimp.

## Setting it up (about five minutes)

Do this signed in to the Google account that should own the enquiries. Emails are sent from that account,
with the guest's address as the reply-to.

1. Create a new Google Sheet and name it "Maroush website enquiries".
2. In the sheet, open **Extensions > Apps Script**.
3. Delete the sample code, paste in everything from `google-apps-script.gs`, and save.
4. Click **Deploy > New deployment**. Choose the type **Web app**.
5. Set **Execute as: Me** and **Who has access: Anyone**, then click **Deploy**.
6. Approve the permissions Google asks for (the sheet and sending email).
7. Copy the **Web app URL**. It ends in `/exec`.
8. Paste that URL into `FORM_ENDPOINT` in `src/build.py`, rebuild, and copy the pages to the live repo. (Done on 1 December 2026.)

## Changing where things go

Edit the `INBOX` addresses, `COPY_TO` or `SENDER_NAME` (the name the emails show as coming from) at the top of the script, then **Deploy > Manage deployments > Edit > New version**.
The web app URL stays the same, so the website does not need to change.

## The catering page form

The catering page uses Maroush's own Google Form, which does not pass through the script above.
`catering-form-email.gs` goes inside that form (three dots > Apps Script) and emails each response to
catering@maroush.com with a blind copy to maroush@thewonder.group. It needs one trigger:
function `onFormSubmit`, event source "From form", event type "On form submit".
