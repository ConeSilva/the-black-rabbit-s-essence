from allauth.account.adapter import DefaultAccountAdapter
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.sites.shortcuts import get_current_site


class CustomAccountAdapter(DefaultAccountAdapter):
    def send_confirmation_mail(self, request, emailconfirmation, signup):
        # Obtenemos el sitio actual usando Django, no self.get_current_site
        current_site = get_current_site(request)
        activate_url = self.get_email_confirmation_url(request, emailconfirmation)

        ctx = {
            "user": emailconfirmation.email_address.user,
            "activate_url": activate_url,
            "current_site": current_site,
            "key": emailconfirmation.key,
        }

        subject = render_to_string(
            "account/email/email_confirmation_subject.txt", ctx
        ).strip()

        text_body = render_to_string(
            "account/email/email_confirmation_message.txt", ctx
        )
        html_body = render_to_string(
            "account/email/email_confirmation_message.html", ctx
        )

        msg = EmailMultiAlternatives(
            subject,
            text_body,
            self.get_from_email(),
            [emailconfirmation.email_address.email],
        )
        msg.attach_alternative(html_body, "text/html")
        msg.send()
