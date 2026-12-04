/**
 * Maroush catering enquiry form (the Google Form embedded on the catering page)
 *
 * Emails every new response, with all the answers, to the catering inbox, with a blind copy to the agency.
 * This script lives inside the Google Form itself: open the form to edit, then the three dots > Apps Script.
 * It needs one trigger: function onFormSubmit, event source "From form", event type "On form submit".
 */

var SEND_TO = 'catering@maroush.com';
var COPY_TO = 'maroush@thewonder.group';   // blind copy; set to '' to switch it off
var SENDER_NAME = 'Maroush Website';

function onFormSubmit(e) {
  var lines = [];
  var replyTo = e.response.getRespondentEmail() || '';
  var name = '';

  e.response.getItemResponses().forEach(function (item) {
    var question = item.getItem().getTitle();
    var answer = item.getResponse();
    if (Array.isArray(answer)) answer = answer.join(', ');
    answer = String(answer == null ? '' : answer).trim();
    lines.push(question + ': ' + (answer || '-'));

    // Use the guest's email as the reply-to, and their name in the subject, if the form asks for them.
    if (!replyTo && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(answer)) replyTo = answer;
    if (!name && /name/i.test(question)) name = answer;
  });

  var mail = {
    to: SEND_TO,
    name: SENDER_NAME,
    subject: 'Website: Catering enquiry' + (name ? ' from ' + name : ''),
    body: lines.join('\n') + '\n\nSent from the catering form on maroush.com.' +
          (replyTo ? '\nReply to this email to answer the guest directly.' : '')
  };
  if (replyTo) mail.replyTo = replyTo;
  if (COPY_TO) mail.bcc = COPY_TO;
  MailApp.sendEmail(mail);
}
