from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

class FarcasterAccountAdapter(DefaultSocialAccountAdapter):
    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        extra_data = sociallogin.account.extra_data
        user.username = extra_data.get('username')
        return user
