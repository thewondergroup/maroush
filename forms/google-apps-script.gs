/**
 * Maroush website forms
 *
 * Receives the contact form and the private dining form from the website,
 * saves each enquiry as a row in this Google Sheet, and emails it to the right inbox.
 *
 * Routing:
 *   Contact form                     -> hello@maroush.com
 *   Contact form, topic "Catering"   -> catering@maroush.com
 *   Private dining form              -> hello@maroush.com
 *   A blind copy of everything       -> maroush@thewonder.group
 *   Every email shows as coming from "Maroush Website"
 *
 * Catering enquiries from the catering page use Maroush's own Google Form, not this script.
 * Setup steps are in README.md in this folder.
 */

var INBOX = {
  general: 'hello@maroush.com',
  catering: 'catering@maroush.com',
  privateDining: 'hello@maroush.com'
};

// A copy of every enquiry also goes here (blind copy, so it does not show on the email Maroush receives).
// Set to '' to switch the copy off.
var COPY_TO = 'maroush@thewonder.group';

// The name the emails show as coming from. The address behind it is the Google account that deployed this script.
var SENDER_NAME = 'Maroush Website';

// Field names sent by the website, with the label to show in the sheet and the email.
var FORMS = {
  'contact': {
    title: 'Contact form',
    fields: [['m-name', 'Name'], ['m-email', 'Email'], ['m-phone', 'Phone'], ['m-topic', 'Topic'], ['m-msg', 'Message']],
    email: 'm-email', name: 'm-name'
  },
  'private-dining': {
    title: 'Private dining enquiry',
    fields: [['p-name', 'Name'], ['p-email', 'Email'], ['p-phone', 'Phone'], ['p-date', 'Date'], ['p-guests', 'Guests'],
             ['p-where', 'Where'], ['p-occasion', 'Occasion'], ['p-msg', 'Notes']],
    email: 'p-email', name: 'p-name'
  }
};

function doPost(e) {
  try {
    var p = (e && e.parameter) || {};

    // Hidden field that real visitors never fill in. If it has a value, it's a bot: accept and ignore.
    if (p.website) return reply({ ok: true });

    var key = FORMS[p.form] ? p.form : 'contact';
    var form = FORMS[key];
    var email = clean(p[form.email]);
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return reply({ ok: false, error: 'email' });

    var to = INBOX.general;
    if (key === 'private-dining') to = INBOX.privateDining;
    if (key === 'contact' && clean(p['m-topic']) === 'Catering') to = INBOX.catering;

    // 1. Save the row
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sheet = ss.getSheetByName(form.title) || ss.insertSheet(form.title);
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(['Received', 'Sent to'].concat(form.fields.map(function (f) { return f[1]; })).concat(['Page']));
      sheet.setFrozenRows(1);
    }
    sheet.appendRow([new Date(), to].concat(form.fields.map(function (f) { return safeCell(clean(p[f[0]])); })).concat([clean(p.page)]));

    // 2. Email it
    var lines = form.fields.map(function (f) { return f[1] + ': ' + (clean(p[f[0]]) || '-'); });
    var topic = key === 'contact' && clean(p['m-topic']) ? ' (' + clean(p['m-topic']) + ')' : '';
    var mail = {
      to: to,
      name: SENDER_NAME,
      replyTo: email,
      subject: 'Website: ' + form.title + topic + ' from ' + (clean(p[form.name]) || email),
      body: lines.join('\n') + '\n\nSent from: ' + (clean(p.page) || 'maroush.com') + '\nReply to this email to answer the guest directly.'
    };
    if (COPY_TO) mail.bcc = COPY_TO;
    MailApp.sendEmail(mail);

    return reply({ ok: true });
  } catch (err) {
    return reply({ ok: false, error: String(err) });
  }
}

// Lets you open the web app link in a browser to check it is live.
function doGet() {
  return reply({ ok: true, service: 'Maroush website forms' });
}

function clean(v) {
  return String(v == null ? '' : v).replace(/\s+$/, '').slice(0, 5000);
}

// Stops a message that starts with = + - or @ being treated as a spreadsheet formula.
function safeCell(v) {
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function reply(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
