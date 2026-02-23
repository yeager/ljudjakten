#!/usr/bin/env python3

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

import sys, random, subprocess, requests
from gi.repository import Gtk, Adw, GdkPixbuf, Gdk
import gettext

_ = gettext.gettext

# Sound categories with ARASAAC pictograms and sound effects
SOUND_CATEGORIES = {
    'animals': {
        'name': _('Animal Sounds'),
        'icon': '🐶',
        'items': [
            {'name': 'dog', 'pictogram_id': '2271', 'sound': 'woof woof'},
            {'name': 'cat', 'pictogram_id': '2096', 'sound': 'meow meow'},
            {'name': 'cow', 'pictogram_id': '2116', 'sound': 'moo moo'},
            {'name': 'pig', 'pictogram_id': '2558', 'sound': 'oink oink'},
            {'name': 'duck', 'pictogram_id': '2160', 'sound': 'quack quack'},
            {'name': 'chicken', 'pictogram_id': '2105', 'sound': 'cluck cluck'},
            {'name': 'horse', 'pictogram_id': '2384', 'sound': 'neigh neigh'},
            {'name': 'bird', 'pictogram_id': '2014', 'sound': 'tweet tweet'},
        ]
    },
    'vehicles': {
        'name': _('Vehicle Sounds'),
        'icon': '🚗',
        'items': [
            {'name': 'car', 'pictogram_id': '2094', 'sound': 'vroom vroom'},
            {'name': 'truck', 'pictogram_id': '2764', 'sound': 'rumble rumble'},
            {'name': 'motorcycle', 'pictogram_id': '2497', 'sound': 'rev rev'},
            {'name': 'train', 'pictogram_id': '2757', 'sound': 'choo choo'},
            {'name': 'airplane', 'pictogram_id': '1939', 'sound': 'whoosh whoosh'},
            {'name': 'bus', 'pictogram_id': '2077', 'sound': 'beep beep'},
            {'name': 'ambulance', 'pictogram_id': '1951', 'sound': 'wee woo wee woo'},
            {'name': 'fire truck', 'pictogram_id': '2193', 'sound': 'nee naw nee naw'},
        ]
    },
    'household': {
        'name': _('House Sounds'),
        'icon': '🏠',
        'items': [
            {'name': 'clock', 'pictogram_id': '2106', 'sound': 'tick tock'},
            {'name': 'phone', 'pictogram_id': '2551', 'sound': 'ring ring'},
            {'name': 'door', 'pictogram_id': '2156', 'sound': 'knock knock'},
            {'name': 'vacuum', 'pictogram_id': '2780', 'sound': 'whirr whirr'},
            {'name': 'washing machine', 'pictogram_id': '2810', 'sound': 'swish swish'},
            {'name': 'microwave', 'pictogram_id': '2481', 'sound': 'beep beep beep'},
            {'name': 'doorbell', 'pictogram_id': '2157', 'sound': 'ding dong'},
            {'name': 'shower', 'pictogram_id': '2679', 'sound': 'splash splash'},
        ]
    },
    'instruments': {
        'name': _('Music Sounds'),
        'icon': '🎵',
        'items': [
            {'name': 'piano', 'pictogram_id': '2554', 'sound': 'plink plink'},
            {'name': 'guitar', 'pictogram_id': '2343', 'sound': 'strum strum'},
            {'name': 'drum', 'pictogram_id': '2159', 'sound': 'boom boom'},
            {'name': 'trumpet', 'pictogram_id': '2765', 'sound': 'toot toot'},
            {'name': 'violin', 'pictogram_id': '2799', 'sound': 'screech screech'},
            {'name': 'bell', 'pictogram_id': '1999', 'sound': 'ding ding'},
            {'name': 'whistle', 'pictogram_id': '2822', 'sound': 'tweet tweet'},
            {'name': 'tambourine', 'pictogram_id': '2719', 'sound': 'shake shake'},
        ]
    }
}

class SoundPlayer:
    @staticmethod
    def play_sound_effect(sound_text):
        """Play sound using TTS"""
        try:
            subprocess.Popen(['espeak-ng', '-s', '120', sound_text])
        except: pass
    
    @staticmethod
    def play_success():
        try:
            subprocess.Popen(['play', '-n', 'synth', '0.5', 'sine', '800'])
        except: pass
    
    @staticmethod
    def play_error():
        try:
            subprocess.Popen(['play', '-n', 'synth', '0.3', 'sine', '400'])
        except: pass
    
    @staticmethod
    def play_celebration():
        try:
            subprocess.Popen(['play', '-n', 'synth', '1.0', 'sine', '523,659,784'])
        except: pass

class SoundHuntGame(Gtk.Box):
    def __init__(self, category_data, difficulty):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        self.items = category_data['items']
        self.difficulty = difficulty  # 'easy' (3), 'medium' (6), 'hard' (9)
        self.current_sound = None
        self.score = 0
        self.questions = 0
        self.max_questions = 8
        
        self._setup_ui()
        self._next_question()
    
    def _setup_ui(self):
        # Progress bar
        self.progress = Gtk.ProgressBar()
        self.progress.set_show_text(True)
        self.append(self.progress)
        
        # Sound instruction area
        sound_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        sound_box.set_halign(Gtk.Align.CENTER)
        self.append(sound_box)
        
        self.instruction_label = Gtk.Label()
        self.instruction_label.add_css_class("instruction")
        sound_box.append(self.instruction_label)
        
        # Play sound button
        self.play_button = Gtk.Button()
        self.play_button.set_size_request(200, 80)
        self.play_button.add_css_class("play-button")
        self.play_button.connect('clicked', self._play_current_sound)
        sound_box.append(self.play_button)
        
        # Picture grid
        self.picture_grid = Gtk.FlowBox()
        self.picture_grid.set_selection_mode(Gtk.SelectionMode.NONE)
        num_cols = 3 if self.difficulty == 'easy' else 3 if self.difficulty == 'medium' else 3
        self.picture_grid.set_max_children_per_line(num_cols)
        self.picture_grid.set_homogeneous(True)
        self.picture_grid.set_halign(Gtk.Align.CENTER)
        self.append(self.picture_grid)
        
        # Next button
        self.next_button = Gtk.Button.new_with_label(_("Next Question"))
        self.next_button.set_size_request(-1, 60)
        self.next_button.add_css_class("suggested-action")
        self.next_button.connect('clicked', lambda b: self._next_question())
        self.next_button.set_visible(False)
        self.append(self.next_button)
    
    def _next_question(self):
        if self.questions >= self.max_questions:
            self._show_results()
            return
        
        self.questions += 1
        self.current_sound = random.choice(self.items)
        
        # Update progress
        self.progress.set_fraction((self.questions - 1) / self.max_questions)
        self.progress.set_text(f"{_('Question')} {self.questions}/{self.max_questions}")
        
        # Set instruction
        self.instruction_label.set_markup(f"<span size='24000' weight='bold'>{_('Listen to the sound and find what makes it!')}</span>")
        self.play_button.set_label(f"🔊 {_('Play Sound')}")
        
        # Clear grid
        child = self.picture_grid.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.picture_grid.remove(child)
            child = next_child
        
        # Create choices
        num_choices = 3 if self.difficulty == 'easy' else 6 if self.difficulty == 'medium' else 9
        choices = [self.current_sound]
        wrong_choices = [item for item in self.items if item != self.current_sound]
        choices.extend(random.sample(wrong_choices, min(num_choices - 1, len(wrong_choices))))
        random.shuffle(choices)
        
        # Add picture buttons
        for choice in choices:
            button = self._create_picture_button(choice)
            self.picture_grid.append(button)
        
        self.next_button.set_visible(False)
        
        # Auto-play sound after setup
        GObject.timeout_add(1000, self._play_current_sound)
    
    def _create_picture_button(self, item):
        button = Gtk.Button()
        size = 120 if self.difficulty == 'easy' else 100 if self.difficulty == 'medium' else 80
        button.set_size_request(size, size)
        button.add_css_class("picture-choice")
        
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        
        image = Gtk.Image()
        image.set_size_request(size-20, size-30)
        
        # Load ARASAAC image
        url = f"https://static.arasaac.org/pictograms/{item['pictogram_id']}/{item['pictogram_id']}_500.png"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                loader = GdkPixbuf.PixbufLoader()
                loader.write(response.content)
                loader.close()
                pixbuf = loader.get_pixbuf()
                scaled = pixbuf.scale_simple(size-20, size-30, GdkPixbuf.InterpType.BILINEAR)
                image.set_from_pixbuf(scaled)
        except:
            image.set_from_icon_name("audio-speakers-symbolic")
        
        box.append(image)
        
        # Add name label
        if self.difficulty == 'easy':
            label = Gtk.Label()
            label.set_markup(f"<span size='12000' weight='bold'>{item['name'].title()}</span>")
            box.append(label)
        
        button.set_child(box)
        button.item_data = item
        button.connect('clicked', self._on_answer)
        return button
    
    def _play_current_sound(self, button=None):
        """Play the current sound"""
        if self.current_sound:
            SoundPlayer.play_sound_effect(self.current_sound['sound'])
        return False  # For timeout_add
    
    def _on_answer(self, button):
        correct = button.item_data == self.current_sound
        
        # Disable all buttons
        child = self.picture_grid.get_first_child()
        while child:
            child.get_child().set_sensitive(False)
            child = child.get_next_sibling()
        
        if correct:
            button.add_css_class("correct")
            SoundPlayer.play_success()
            self.score += 1
            
            # Show what makes this sound
            self.instruction_label.set_markup(f"<span size='20000' weight='bold'>✅ {_('Correct!')} {self.current_sound['name'].title()} {_('makes')} \"{self.current_sound['sound']}\"</span>")
        else:
            button.add_css_class("wrong")
            # Highlight correct answer
            child = self.picture_grid.get_first_child()
            while child:
                btn = child.get_child()
                if btn.item_data == self.current_sound:
                    btn.add_css_class("correct")
                    break
                child = child.get_next_sibling()
            SoundPlayer.play_error()
            
            # Show correct answer
            self.instruction_label.set_markup(f"<span size='20000' weight='bold'>❌ {self.current_sound['name'].title()} {_('makes')} \"{self.current_sound['sound']}\"</span>")
        
        # Update play button to replay the sound
        self.play_button.set_label(f"🔊 {_('Hear Again')}: \"{self.current_sound['sound']}\"")
        
        self.next_button.set_visible(True)
    
    def _show_results(self):
        child = self.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.remove(child)
            child = next_child
        
        results_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        results_box.set_halign(Gtk.Align.CENTER)
        results_box.set_valign(Gtk.Align.CENTER)
        
        percentage = (self.score / self.max_questions) * 100
        
        if percentage >= 90:
            emoji, message = "🎵", _("Amazing! You have great ears!")
        elif percentage >= 70:
            emoji, message = "🔊", _("Excellent listening skills!")
        elif percentage >= 50:
            emoji, message = "👂", _("Good job! Keep listening!")
        else:
            emoji, message = "🎧", _("Practice makes perfect!")
        
        trophy = Gtk.Label()
        trophy.set_markup(f"<span size='80000'>{emoji}</span>")
        results_box.append(trophy)
        
        score = Gtk.Label()
        score.set_markup(f"<span size='32000' weight='bold'>{self.score}/{self.max_questions} {_('Correct')}</span>")
        results_box.append(score)
        
        msg = Gtk.Label()
        msg.set_markup(f"<span size='20000'>{message}</span>")
        results_box.append(msg)
        
        # Play final sound celebration
        play_final = Gtk.Button.new_with_label(_("🎉 Celebration Sounds!"))
        play_final.set_size_request(200, 60)
        play_final.add_css_class("suggested-action")
        play_final.connect('clicked', lambda b: SoundPlayer.play_sound_effect("hooray hooray clap clap yay yay"))
        results_box.append(play_final)
        
        self.append(results_box)
        
        SoundPlayer.play_celebration()

class SoundHuntWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title(_("Sound Hunt"))
        self.set_default_size(900, 700)
        self._setup_ui()
    
    def _setup_ui(self):
        header = Adw.HeaderBar()
        self.set_titlebar(header)
        
        self.stack = Adw.ViewStack()
        self.set_content(self.stack)
        
        self._show_category_selection()
    
    def _show_category_selection(self):
        self.stack.remove_all()
        
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=30)
        main_box.set_margin_start(40)
        main_box.set_margin_end(40)
        main_box.set_margin_top(40)
        main_box.set_margin_bottom(40)
        
        title = Gtk.Label()
        title.set_markup(f"<span size='40000' weight='bold'>{_('Sound Hunt!')}</span>")
        title.add_css_class("title-1")
        main_box.append(title)
        
        subtitle = Gtk.Label()
        subtitle.set_markup(f"<span size='18000'>{_('Listen to sounds and find what makes them!')}</span>")
        main_box.append(subtitle)
        
        # Categories
        flow = Gtk.FlowBox()
        flow.set_selection_mode(Gtk.SelectionMode.NONE)
        flow.set_max_children_per_line(2)
        flow.set_homogeneous(True)
        main_box.append(flow)
        
        for cat_id, cat_data in SOUND_CATEGORIES.items():
            button = Gtk.Button()
            button.set_size_request(250, 150)
            button.add_css_class("category-button")
            
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            
            icon = Gtk.Label()
            icon.set_markup(f"<span size='48000'>{cat_data['icon']}</span>")
            box.append(icon)
            
            name = Gtk.Label()
            name.set_markup(f"<span size='20000' weight='bold'>{cat_data['name']}</span>")
            box.append(name)
            
            button.set_child(box)
            button.cat_id = cat_id
            button.connect('clicked', self._on_category_selected)
            flow.append(button)
        
        page = Adw.ViewStackPage()
        page.set_child(main_box)
        self.stack.add_page(page)
    
    def _on_category_selected(self, button):
        cat_id = button.cat_id
        self._show_difficulty_selection(cat_id)
    
    def _show_difficulty_selection(self, cat_id):
        cat_data = SOUND_CATEGORIES[cat_id]
        
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=30)
        main_box.set_margin_start(40)
        main_box.set_margin_end(40)
        main_box.set_margin_top(40)
        main_box.set_margin_bottom(40)
        
        back = Gtk.Button.new_with_label("← " + _("Back"))
        back.connect('clicked', lambda b: self._show_category_selection())
        main_box.append(back)
        
        title = Gtk.Label()
        title.set_markup(f"<span size='32000' weight='bold'>{cat_data['name']} - {_('Choose Level')}</span>")
        main_box.append(title)
        
        # Difficulty buttons
        diff_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        diff_box.set_halign(Gtk.Align.CENTER)
        main_box.append(diff_box)
        
        difficulties = [
            ('easy', _('Easy'), _('3 pictures + words')),
            ('medium', _('Medium'), _('6 pictures only')),
            ('hard', _('Hard'), _('9 pictures only'))
        ]
        
        for diff, name, desc in difficulties:
            btn = Gtk.Button()
            btn.set_size_request(200, 120)
            btn.add_css_class("difficulty-button")
            
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            
            label = Gtk.Label()
            label.set_markup(f"<span size='18000' weight='bold'>{name}</span>")
            box.append(label)
            
            desc_label = Gtk.Label()
            desc_label.set_markup(f"<span size='14000'>{desc}</span>")
            desc_label.set_wrap(True)
            box.append(desc_label)
            
            btn.set_child(box)
            btn.difficulty = diff
            btn.cat_id = cat_id
            btn.connect('clicked', self._start_game)
            diff_box.append(btn)
        
        page = Adw.ViewStackPage()
        page.set_child(main_box)
        self.stack.add_page(page)
    
    def _start_game(self, button):
        cat_id = button.cat_id
        difficulty = button.difficulty
        cat_data = SOUND_CATEGORIES[cat_id]
        
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        main_box.set_margin_start(20)
        main_box.set_margin_end(20)
        main_box.set_margin_top(20)
        main_box.set_margin_bottom(20)
        
        back = Gtk.Button.new_with_label("← " + _("Back"))
        back.connect('clicked', lambda b: self._show_difficulty_selection(cat_id))
        main_box.append(back)
        
        game = SoundHuntGame(cat_data, difficulty)
        main_box.append(game)
        
        page = Adw.ViewStackPage()
        page.set_child(main_box)
        self.stack.add_page(page)

class SoundHuntApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.example.ljudjakten")
        self.connect("activate", self._on_activate)
    
    def _on_activate(self, app):
        window = SoundHuntWindow(self)
        window.present()
        self._load_css()
    
    def _load_css(self):
        css = """
        * { font-size: 16px; font-weight: 500; }
        .title-1 { font-size: 40px; font-weight: 700; color: #1976D2; }
        .instruction { font-size: 24px; font-weight: 600; color: #1976D2; text-align: center; }
        button { font-size: 18px; font-weight: 600; min-height: 60px; }
        .category-button { background: linear-gradient(45deg, #E8F5E8, #C8E6C9); border: 3px solid #4CAF50; }
        .difficulty-button { background: linear-gradient(45deg, #FFF3E0, #FFE0B2); border: 3px solid #FF9800; }
        .play-button { background: linear-gradient(45deg, #E3F2FD, #BBDEFB); border: 3px solid #2196F3; }
        .play-button:hover { transform: scale(1.05); }
        .picture-choice { background: #F5F5F5; border: 3px solid #9E9E9E; }
        .picture-choice:hover { transform: scale(1.02); }
        .correct { background: #C8E6C9 !important; border-color: #4CAF50 !important; }
        .wrong { background: #FFCDD2 !important; border-color: #F44336 !important; }
        """
        
        provider = Gtk.CssProvider()
        provider.load_from_data(css.encode())
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

def main():
    app = SoundHuntApp()
    app.run(sys.argv)

if __name__ == "__main__":
    main()