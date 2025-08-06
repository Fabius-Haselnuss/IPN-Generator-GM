import string
import random
from inventree.part import Part
from inventree.plugin import InvenTreePlugin
from inventree.plugin.mixins import PartMixin, SettingMixin
from inventree.setting import Setting, SettingType

class IPNGeneratorPlugin(PartMixin, SettingMixin, InvenTreePlugin):

    PLUGIN_NAME = "IPN Generator by GrischaMedia.ch"
    PLUGIN_SLUG = "ipn_generator_gm"
    PLUGIN_VERSION = "1.0.0"
    PLUGIN_AUTHOR = "GrischaMedia.ch"
    PLUGIN_DESCRIPTION = "Generiert eine eindeutige, zufällige IPN für neue Teile und bei der Bearbeitung, wenn diese nicht gesetzt ist."

    SETTINGS = {
        'LENGTH': Setting(
            name='IPN-Länge',
            description='Anzahl der Zeichen für die generierte IPN.',
            setting_type=SettingType.INTEGER,
            default=8
        ),
        'PREFIX': Setting(
            name='IPN-Präfix',
            description='Optionaler statischer Präfix für alle generierten IPNs.',
            setting_type=SettingType.STRING,
            default=''
        ),
        'CHARACTERS': Setting(
            name='Erlaubte Zeichen',
            description='Erlaubter Zeichensatz für den zufälligen Teil der IPN.',
            setting_type=SettingType.CHOICE,
            choices=[
                ('DIGITS', 'Ziffern (0-9)'),
                ('LETTERS', 'Buchstaben (A-Z)'),
                ('ALPHANUMERIC', 'Alphanumerisch (A-Z, 0-9)')
            ],
            default='ALPHANUMERIC'
        ),
    }

    def generate_unique_ipn(self):
        """Generiert eine zufällige, einmalige IPN basierend auf den Einstellungen."""
        
        prefix = self.get_setting('PREFIX')
        length = self.get_setting('LENGTH')
        char_set = self.get_setting('CHARACTERS')

        if char_set == 'DIGITS':
            characters = string.digits
        elif char_set == 'LETTERS':
            characters = string.ascii_uppercase
        else:
            characters = string.ascii_uppercase + string.digits
        
        if length <= 0:
            length = 8

        while True:
            random_part = ''.join(random.choice(characters) for _ in range(length))
            new_ipn = f'{prefix}{random_part}'
            
            if not Part.objects.filter(IPN=new_ipn).exists():
                return new_ipn

    def save_part(self, part: Part):
        """Generiert und setzt eine IPN, wenn das Teil keine hat, bei jedem Speichervorgang."""
        if not part.IPN:
            part.IPN = self.generate_unique_ipn()
        
        super().save_part(part)