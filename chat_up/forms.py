from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.validators import UnicodeUsernameValidator
from .models import Profile, Tag, ChatMessage

class SpaceAllowedUsernameValidator(UnicodeUsernameValidator):
    """
    Custom validator to allow spaces in usernames, 
    matching the 'Spaces allowed' promise in the Canvas.
    """
    # Moving the hyphen to the end prevents 'bad character range' errors.
    # Added a space to the allowed character set.
    regex = r'^[\w.@+ -]+\Z'
    message = 'Enter a valid username. This value may contain only letters, numbers, spaces, and @/./+/-/_ characters.'

class SignUpForm(UserCreationForm):
    """
    Streamlined signup: removed names/email, added phone, and enabled spaces in username.
    Optimized vertical padding to help the card fit on screen.
    """
    # We redefine the field here to override the model-level constraints
    # Reduced py-3.5 to py-2.5 and text-sm to text-[13px] for a more compact fit
    username = forms.CharField(
        max_length=150,
        validators=[SpaceAllowedUsernameValidator()],
        help_text="Choose any display name. Spaces are welcome!",
        widget=forms.TextInput(attrs={
            'placeholder': 'Your vibe name (e.g. Sunny Day)',
            'class': 'w-full px-3 py-2.5 bg-slate-50 border-2 rounded-2xl outline-none transition-all duration-200 focus:bg-white focus:ring-4 focus:ring-blue-100 border-slate-200 focus:border-blue-500 text-[13px] font-medium'
        })
    )
    
    phone_number = forms.CharField(
        max_length=20,
        required=True,
        label="Phone Number",
        widget=forms.TextInput(attrs={
            'placeholder': '+1 (555) 000-0000', 
            'type': 'tel',
            'class': 'w-full px-3 py-2.5 bg-slate-50 border-2 rounded-2xl outline-none transition-all duration-200 focus:bg-white focus:ring-4 focus:ring-blue-100 border-slate-200 focus:border-blue-500 text-[13px] font-medium'
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "phone_number")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Hide the long default password validation help texts to save vertical space
        if 'password1' in self.fields:
            self.fields['password1'].help_text = ""
        if 'password2' in self.fields:
            self.fields['password2'].help_text = ""

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
        return user

class ProfileForm(forms.ModelForm):
    """Handles the 'Discovery' profile details and Anonymity settings."""
    AVATAR_COLORS = [
        ('bg-blue-500', 'Blue'),
        ('bg-purple-500', 'Purple'),
        ('bg-indigo-600', 'Indigo'),
        ('bg-orange-500', 'Orange'),
        ('bg-red-500', 'Red'),
        ('bg-green-500', 'Green'),
        ('bg-yellow-600', 'Yellow'),
        ('bg-slate-900', 'Midnight'),
    ]

    avatar_color = forms.ChoiceField(
        choices=AVATAR_COLORS, 
        widget=forms.Select(attrs={'class': 'w-full p-2 rounded-lg border border-slate-200 text-sm'})
    )
    
    interests = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text="Select topics you want to talk about."
    )

    class Meta:
        model = Profile
        fields = ["vibe", "topic", "location_area", "interests", "is_anonymous", "avatar_color"]
        widgets = {
            'vibe': forms.TextInput(attrs={
                'placeholder': 'e.g., Feeling adventurous...', 
                'class': 'w-full p-2 rounded-lg border border-slate-200 focus:ring-2 focus:ring-blue-500 outline-none text-sm'
            }),
            'topic': forms.TextInput(attrs={
                'placeholder': 'e.g., Coding, Music...', 
                'class': 'w-full p-2 rounded-lg border border-slate-200 focus:ring-2 focus:ring-blue-500 outline-none text-sm'
            }),
            'location_area': forms.TextInput(attrs={
                'placeholder': 'e.g., Downtown...', 
                'class': 'w-full p-2 rounded-lg border border-slate-200 focus:ring-2 focus:ring-blue-500 outline-none text-sm'
            }),
            'is_anonymous': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-blue-600 border-slate-300 rounded focus:ring-blue-500'
            }),
        }
        labels = {
            'is_anonymous': 'Go Anonymous',
            'location_area': 'Your Area',
            'vibe': 'Current Vibe',
            'topic': 'Topic'
        }

class MessageForm(forms.ModelForm):
    """Simple form for sending messages in the chat view."""
    class Meta:
        model = ChatMessage
        fields = ["text"]
        widgets = {
            'text': forms.Textarea(attrs={
                'placeholder': 'Type your message...',
                'rows': 1,
                'class': 'w-full p-2 rounded-xl border border-slate-200 focus:ring-2 focus:ring-blue-500 outline-none resize-none text-sm'
            }),
        }
        labels = {
            'text': ''
        }