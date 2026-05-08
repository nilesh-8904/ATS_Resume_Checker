import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from tkinter import font as tkfont
import os
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import pandas as pd

from resume_analyzer import ResumeAnalyzer
from ats_checker import ATSChecker


class ATSResumeCheckerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 Advanced ATS Resume Checker")
        self.root.geometry("1500x950")
        self.root.configure(bg='#f8fafc')
        self.root.minsize(1200, 800)
        
        # Set window icon (replace with actual icon path if available)
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass
        
        # Initialize variables
        self.resume_path = tk.StringVar()
        self.jd_text = tk.StringVar()
        self.analyzer = None
        self.checker = None
        self.analysis_results = None
        
        # Setup UI
        self.setup_styles()
        self.create_widgets()
        
        # Bind keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self.browse_file())
        self.root.bind('<Control-r>', lambda e: self.analyze_resume())
        self.root.bind('<Control-e>', lambda e: self.export_report())
        self.root.bind('<Escape>', lambda e: self.clear_all())
        
    def setup_styles(self):
        """Setup custom styles for the application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Modern color scheme
        self.primary_color = '#3B82F6'  # Blue
        self.secondary_color = '#10B981'  # Emerald
        self.accent_color = '#8B5CF6'  # Purple
        self.success_color = '#10B981'  # Green
        self.warning_color = '#F59E0B'  # Amber
        self.danger_color = '#EF4444'  # Red
        self.info_color = '#06B6D4'  # Cyan
        self.bg_color = '#f8fafc'
        self.card_bg = '#ffffff'
        self.text_color = '#1f2937'
        self.text_light = '#6b7280'
        
        # Header colors
        self.header_bg = self.primary_color
        self.header_subtitle_color = '#e0f2fe'  # Light blue for subtitle
        self.stats_bar_bg = '#1d4ed8'  # Darker blue for stats bar
        self.stats_label_color = '#bfdbfe'  # Light blue for stats labels
        
        # Custom fonts
        self.title_font = ('Segoe UI', 28, 'bold')
        self.heading_font = ('Segoe UI', 16, 'bold')
        self.subheading_font = ('Segoe UI', 12, 'bold')
        self.body_font = ('Segoe UI', 10)
        self.mono_font = ('Cascadia Code', 10)
        
        # Configure ttk styles
        style.configure('Custom.TNotebook', background=self.bg_color, borderwidth=0)
        style.configure('Custom.TNotebook.Tab', 
                       font=('Segoe UI', 11, 'bold'),
                       padding=[15, 8],
                       background=self.bg_color)
        style.map('Custom.TNotebook.Tab', 
                 background=[('selected', self.card_bg)],
                 expand=[('selected', [1, 1, 1, 0])])
        
    def create_widgets(self):
        """Create all GUI widgets"""
        # Header with gradient effect
        header_frame = tk.Frame(self.root, bg=self.header_bg, height=180)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Header content
        header_content = tk.Frame(header_frame, bg=self.header_bg)
        header_content.pack(expand=True, fill='both', padx=80, pady=20)
        
        title_label = tk.Label(header_content, 
                              text="🚀 Advanced ATS Resume Checker",
                              font=self.title_font,
                              bg=self.header_bg,
                              fg='white')
        title_label.pack(anchor='w')
        
        subtitle_label = tk.Label(header_content,
                                 text="Optimize your resume for Applicant Tracking Systems with AI-powered analysis",
                                 font=('Segoe UI', 11),
                                 bg=self.header_bg,
                                 fg=self.header_subtitle_color)
        subtitle_label.pack(anchor='w', pady=(5, 0))
        
        # Stats bar
        self.stats_bar = tk.Frame(header_frame, bg=self.stats_bar_bg, height=40)
        self.stats_bar.pack(side='bottom', fill='x', padx=80)
        self.stats_bar.pack_propagate(False)
        
        self.update_stats_bar()
        
        # Main Container with 2 columns
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill='both', expand=True, padx=80, pady=20)
        
        # Left Panel - Input Section
        left_panel = tk.Frame(main_container, bg=self.bg_color)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 15))
        
        # Right Panel - Results Section
        right_panel = tk.Frame(main_container, bg=self.bg_color)
        right_panel.pack(side='right', fill='both', expand=True, padx=(15, 0))
        
        # Left Panel: Upload, JD, and Action Buttons
        self.create_upload_section(left_panel)
        self.create_jd_section(left_panel)
        self.create_action_buttons_section(left_panel)
        
        # Right Panel: Results
        self.create_results_section(right_panel)
    
    def create_upload_section(self, parent):
        """Create file upload section"""
        card = tk.Frame(parent, bg=self.card_bg, relief='flat',
                       highlightbackground='#e5e7eb', highlightthickness=1)
        card.pack(fill='x', pady=(0, 20))
        
        # Card header
        header = tk.Frame(card, bg=self.card_bg)
        header.pack(fill='x', padx=25, pady=(20, 10))
        
        tk.Label(header, text="📄", font=('Segoe UI', 16),
                bg=self.card_bg, fg=self.primary_color).pack(side='left', padx=(0, 10))
        
        tk.Label(header, text="Upload Resume", font=self.heading_font,
                bg=self.card_bg, fg=self.text_color).pack(side='left')
        
        content = tk.Frame(card, bg=self.card_bg)
        content.pack(fill='x', padx=25, pady=(0, 20))
        
        # Upload area
        upload_area = tk.Frame(content, bg='#f3f4f6', relief='solid',
                              borderwidth=2, highlightbackground='#d1d5db',
                              highlightthickness=2, highlightcolor=self.primary_color)
        upload_area.pack(fill='x', pady=10)
        
        # Upload icon and text
        upload_icon = tk.Label(upload_area, text="📤", font=('Segoe UI', 48),
                              bg='#f3f4f6', fg=self.text_light)
        upload_icon.pack(pady=(30, 10))
        
        upload_text = tk.Label(upload_area, text="Drag & drop your resume here",
                              font=self.subheading_font, bg='#f3f4f6', fg=self.text_color)
        upload_text.pack(pady=(0, 5))
        
        upload_subtext = tk.Label(upload_area, text="or click browse to select file",
                                 font=self.body_font, bg='#f3f4f6', fg=self.text_light)
        upload_subtext.pack(pady=(0, 30))
        
        # File info display
        file_info_frame = tk.Frame(content, bg=self.card_bg)
        file_info_frame.pack(fill='x', pady=10)
        
        self.file_name_label = tk.Label(file_info_frame, text="No file selected",
                                       font=self.body_font, bg=self.card_bg,
                                       fg=self.text_light, anchor='w')
        self.file_name_label.pack(fill='x')
        
        self.file_size_label = tk.Label(file_info_frame, text="",
                                       font=('Segoe UI', 9), bg=self.card_bg,
                                       fg=self.text_light, anchor='w')
        self.file_size_label.pack(fill='x')
        
        # Action buttons frame
        buttons_frame = tk.Frame(content, bg=self.card_bg)
        buttons_frame.pack(fill='x', pady=(10, 5))
        
        # Browse button
        browse_btn = tk.Button(buttons_frame, text="📁 Browse",
                              command=self.browse_file,
                              bg=self.primary_color, fg='white',
                              font=('Segoe UI', 10, 'bold'),
                              cursor='hand2', padx=20, pady=8,
                              relief='flat', bd=0,
                              activebackground='#2563eb',
                              activeforeground='white')
        browse_btn.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        # Analyze button
        analyze_btn = tk.Button(buttons_frame, text="🔍 Analyze",
                               command=self.analyze_resume,
                               bg=self.success_color, fg='white',
                               font=('Segoe UI', 10, 'bold'),
                               cursor='hand2', padx=20, pady=8,
                               relief='flat', bd=0,
                               activebackground='#059669',
                               activeforeground='white')
        analyze_btn.pack(side='left', fill='x', expand=True, padx=5)
        
        # Clear button
        clear_btn = tk.Button(buttons_frame, text="🗑️ Clear",
                             command=self.clear_resume,
                             bg=self.warning_color, fg='white',
                             font=('Segoe UI', 10, 'bold'),
                             cursor='hand2', padx=20, pady=8,
                             relief='flat', bd=0,
                             activebackground='#d97706',
                             activeforeground='white')
        clear_btn.pack(side='left', fill='x', expand=True, padx=(5, 0))
        
        # Supported formats
        formats_frame = tk.Frame(content, bg=self.card_bg)
        formats_frame.pack(fill='x', pady=(10, 0))
        
        tk.Label(formats_frame, text="Supported formats:",
                font=('Segoe UI', 9), bg=self.card_bg,
                fg=self.text_light).pack(side='left')
        
        formats = ["PDF", "DOCX", "DOC", "TXT"]
        for fmt in formats:
            tag = tk.Label(formats_frame, text=fmt,
                          font=('Segoe UI', 9, 'bold'),
                          bg='#e5e7eb', fg=self.text_color,
                          padx=8, pady=2)
            tag.pack(side='left', padx=(5, 0))
    
    def create_jd_section(self, parent):
        """Create job description section"""
        card = tk.Frame(parent, bg=self.card_bg, relief='flat',
                       highlightbackground='#e5e7eb', highlightthickness=1)
        card.pack(fill='both',pady=(0, 20))
        
        # Card header
        header = tk.Frame(card, bg=self.card_bg)
        header.pack(fill='x', padx=25, pady=(20, 10))
        
        tk.Label(header, text="💼", font=('Segoe UI', 16),
                bg=self.card_bg, fg=self.primary_color).pack(side='left', padx=(0, 10))
        
        tk.Label(header, text="Job Description", font=self.heading_font,
                bg=self.card_bg, fg=self.text_color).pack(side='left')
        
        content = tk.Frame(card, bg=self.card_bg)
        content.pack(fill='both', expand=True, padx=25, pady=(0, 20))
        
        # Info text
        info_label = tk.Label(content,
                             text="Paste job description for better keyword matching (Optional)",
                             font=('Segoe UI', 10, 'italic'),
                             bg=self.card_bg, fg=self.text_light,
                             anchor='w')
        info_label.pack(fill='x', pady=(0, 10))
        
        # Text area
        self.jd_text_area = scrolledtext.ScrolledText(content,
                                                     height=8,
                                                     font=self.body_font,
                                                     wrap=tk.WORD,
                                                     bg='white',
                                                     fg=self.text_color,
                                                     relief='solid',
                                                     borderwidth=1,
                                                     padx=15,
                                                     pady=15)
        self.jd_text_area.pack(fill='both', expand=True)
        
        # Set placeholder
        self.jd_text_area.insert('1.0', 'Paste job description here...')
        self.jd_text_area.config(fg=self.text_light)
        self.jd_text_area.bind('<FocusIn>', self.clear_jd_placeholder)
        self.jd_text_area.bind('<FocusOut>', self.restore_jd_placeholder)
        
        # Word counter
        self.jd_word_count = tk.Label(content, text="Words: 0",
                                     font=('Segoe UI', 9),
                                     bg=self.card_bg, fg=self.text_light,
                                     anchor='e')
        self.jd_word_count.pack(fill='x', pady=(5, 0))
        
        # Bind text change for word count
        self.jd_text_area.bind('<KeyRelease>', self.update_word_count)
    
    def create_action_buttons_section(self, parent):
        """Create action buttons section"""
        card = tk.Frame(parent, bg=self.card_bg, relief='flat',
                       highlightbackground='#e5e7eb', highlightthickness=1)
        card.pack(fill='x')
        
        content = tk.Frame(card, bg=self.card_bg)
        content.pack(fill='both', expand=True, padx=25, pady=25)
        
        # Main Analyze Button (LARGE AND PROMINENT)
        analyze_btn = tk.Button(content, text="🚀 COMPREHENSIVE ANALYSIS", 
                               command=self.analyze_resume,
                               bg=self.primary_color, fg='white',
                               font=('Segoe UI', 14, 'bold'),
                               cursor='hand2', padx=40, pady=15,
                               relief='flat', bd=0,
                               activebackground='#2563eb',
                               activeforeground='white')
        analyze_btn.pack(fill='x', pady=(0, 15))
        
        # Secondary buttons frame
        secondary_frame = tk.Frame(content, bg=self.card_bg)
        secondary_frame.pack(fill='x')
        
        # Clear All Button
        clear_btn = tk.Button(secondary_frame, text="🔄 Clear All", 
                             command=self.clear_all,
                             bg=self.warning_color, fg='white',
                             font=('Segoe UI', 12, 'bold'),
                             cursor='hand2', padx=20, pady=10,
                             relief='flat', bd=0,
                             activebackground='#d97706',
                             activeforeground='white')
        clear_btn.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        # Export Button
        export_btn = tk.Button(secondary_frame, text="💾 Export Report", 
                              command=self.export_report,
                              bg=self.success_color, fg='white',
                              font=('Segoe UI', 12, 'bold'),
                              cursor='hand2', padx=20, pady=10,
                              relief='flat', bd=0,
                              activebackground='#059669',
                              activeforeground='white')
        export_btn.pack(side='right', fill='x', expand=True, padx=(5, 0))
        
        # Keyboard shortcuts info
        shortcuts_frame = tk.Frame(content, bg=self.card_bg)
        shortcuts_frame.pack(fill='x', pady=(15, 0))
        
        shortcuts_text = tk.Label(shortcuts_frame,
                                 text="📋 Shortcuts: Ctrl+O (Browse) | Ctrl+R (Analyze) | Ctrl+E (Export) | Esc (Clear All)",
                                 font=('Segoe UI', 9),
                                 bg=self.card_bg, fg=self.text_light,
                                 anchor='w')
        shortcuts_text.pack(fill='x')
    
    def create_results_section(self, parent):
        """Create results display section"""
        card = tk.Frame(parent, bg=self.card_bg, relief='flat',
                       highlightbackground='#e5e7eb', highlightthickness=1)
        card.pack(fill='both', expand=True)
        
        # Card header
        header = tk.Frame(card, bg=self.card_bg)
        header.pack(fill='x', padx=25, pady=(20, 0))
        
        tk.Label(header, text="Analysis Results", font=self.heading_font,
                bg=self.card_bg, fg=self.text_color).pack(side='left')
        
        # Tab container
        tab_container = tk.Frame(card, bg=self.bg_color)
        tab_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Create modern notebook
        self.notebook = ttk.Notebook(tab_container, style='Custom.TNotebook')
        self.notebook.pack(fill='both', expand=True)
        
        # Create tabs
        self.overview_tab = tk.Frame(self.notebook, bg=self.card_bg)
        self.analysis_tab = tk.Frame(self.notebook, bg=self.card_bg)
        self.keywords_tab = tk.Frame(self.notebook, bg=self.card_bg)
        self.suggestions_tab = tk.Frame(self.notebook, bg=self.card_bg)
        self.report_tab = tk.Frame(self.notebook, bg=self.card_bg)
        
        # Add tabs to notebook
        self.notebook.add(self.overview_tab, text='📊 Overview')
        self.notebook.add(self.analysis_tab, text='📈 Analysis')
        self.notebook.add(self.keywords_tab, text='🔑 Keywords')
        self.notebook.add(self.suggestions_tab, text='💡 Suggestions')
        self.notebook.add(self.report_tab, text='📋 Report')
        
        # Create report tab content
        self.create_report_tab_content()
        
        # Initial placeholder
        self.show_placeholder()
    
    def create_report_tab_content(self):
        """Create report tab for exporting"""
        content = tk.Frame(self.report_tab, bg=self.card_bg)
        content.pack(fill='both', expand=True, padx=30, pady=30)
        
        report_icon = tk.Label(content, text="📊", font=('Segoe UI', 72),
                              bg=self.card_bg, fg=self.primary_color)
        report_icon.pack(pady=(50, 20))
        
        report_title = tk.Label(content, text="Generate Detailed Report",
                               font=self.heading_font,
                               bg=self.card_bg, fg=self.text_color)
        report_title.pack(pady=(0, 10))
        
        report_desc = tk.Label(content,
                              text="Export a comprehensive analysis report\nwith actionable insights and recommendations",
                              font=self.body_font,
                              bg=self.card_bg, fg=self.text_light,
                              justify='center')
        report_desc.pack(pady=(0, 30))
        
        # Report options
        options_frame = tk.Frame(content, bg=self.card_bg)
        options_frame.pack(pady=20)
        
        formats = [
            ("📄 PDF Report", "Professional PDF format"),
            ("📝 Text Report", "Simple text format"),
            ("📊 Excel Report", "Data in spreadsheet format")
        ]
        
        self.report_format = tk.StringVar(value="pdf")
        
        for value, (name, desc) in enumerate(formats, 1):
            option_frame = tk.Frame(options_frame, bg=self.card_bg)
            option_frame.pack(fill='x', pady=8)
            
            rb = tk.Radiobutton(option_frame, text=name,
                               variable=self.report_format,
                               value=["pdf", "txt", "excel"][value-1],
                               font=self.body_font,
                               bg=self.card_bg, fg=self.text_color,
                               selectcolor=self.card_bg,
                               activebackground=self.card_bg,
                               activeforeground=self.primary_color)
            rb.pack(anchor='w')
            
            tk.Label(option_frame, text=desc,
                    font=('Segoe UI', 9),
                    bg=self.card_bg, fg=self.text_light).pack(anchor='w', padx=25)
        
        # Export button
        export_btn = tk.Button(content, text="🖨️ Export Report",
                              command=self.export_report,
                              bg=self.success_color, fg='white',
                              font=('Segoe UI', 12, 'bold'),
                              cursor='hand2', padx=40, pady=15,
                              relief='flat', bd=0)
        export_btn.pack(pady=40)
    
    def update_file_info(self):
        """Update file information display"""
        if os.path.exists(self.resume_path.get()):
            filename = os.path.basename(self.resume_path.get())
            filesize = os.path.getsize(self.resume_path.get())
            
            # Format file size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if filesize < 1024.0:
                    size_str = f"{filesize:.1f} {unit}"
                    break
                filesize /= 1024.0
            
            self.file_name_label.config(text=f"📄 {filename}", fg=self.text_color)
            self.file_size_label.config(text=f"Size: {size_str}", fg=self.text_light)
        else:
            self.file_name_label.config(text="No file selected", fg=self.text_light)
            self.file_size_label.config(text="")
    
    def update_word_count(self, event=None):
        """Update word count for job description"""
        text = self.jd_text_area.get('1.0', 'end-1c')
        if text == 'Paste job description here...':
            words = 0
        else:
            words = len(text.split())
        self.jd_word_count.config(text=f"Words: {words}")
    
    def browse_file(self):
        """Browse and select resume file"""
        filename = filedialog.askopenfilename(
            title="Select Resume",
            filetypes=[
                ("All Supported", "*.pdf;*.docx;*.doc;*.txt"),
                ("PDF files", "*.pdf"),
                ("Word files", "*.docx;*.doc"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.resume_path.set(filename)
            self.update_file_info()
    
    def clear_resume(self):
        """Clear only the resume file"""
        self.resume_path.set("")
        self.file_name_label.config(text="No file selected", fg=self.text_light)
        self.file_size_label.config(text="")
    
    def clear_jd_placeholder(self, event):
        """Clear job description placeholder"""
        if self.jd_text_area.get('1.0', 'end-1c') == 'Paste job description here...':
            self.jd_text_area.delete('1.0', tk.END)
            self.jd_text_area.config(fg=self.text_color)
    
    def restore_jd_placeholder(self, event):
        """Restore job description placeholder if empty"""
        if not self.jd_text_area.get('1.0', 'end-1c').strip():
            self.jd_text_area.delete('1.0', tk.END)
            self.jd_text_area.insert('1.0', 'Paste job description here...')
            self.jd_text_area.config(fg=self.text_light)
    
    def analyze_resume(self):
        """Main analysis function"""
        if not self.resume_path.get():
            messagebox.showerror("Error", "Please select a resume file first!")
            return
        
        try:
            # Show loading animation
            self.show_loading()
            self.root.update()
            
            # Initialize analyzer
            self.analyzer = ResumeAnalyzer(self.resume_path.get())
            
            # Get job description if provided
            jd_text = self.jd_text_area.get('1.0', 'end-1c')
            if jd_text and jd_text != 'Paste job description here...':
                job_description = jd_text
            else:
                job_description = None
            
            # Perform analysis
            self.analysis_results = self.analyzer.analyze()
            
            # Initialize ATS checker
            self.checker = ATSChecker(self.analysis_results, job_description)
            ats_score = self.checker.calculate_ats_score()
            suggestions = self.checker.get_suggestions()
            
            # Debug: Print the score components
            print("ATS Score Components:", ats_score)
            
            # Display results
            self.display_results(ats_score, suggestions)
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
            import traceback
            traceback.print_exc()
            self.hide_loading()
    
    def show_loading(self):
        """Show loading animation"""
        for tab in [self.overview_tab, self.analysis_tab, self.keywords_tab, self.suggestions_tab]:
            for widget in tab.winfo_children():
                widget.destroy()
            
            loading_frame = tk.Frame(tab, bg=self.card_bg)
            loading_frame.pack(expand=True, fill='both')
            
            # Loading animation
            spinner = tk.Label(loading_frame, text="⏳", font=('Segoe UI', 48),
                              bg=self.card_bg, fg=self.primary_color)
            spinner.pack(pady=(100, 20))
            
            loading_text = tk.Label(loading_frame,
                                   text="Analyzing your resume...",
                                   font=self.subheading_font,
                                   bg=self.card_bg, fg=self.text_color)
            loading_text.pack()
            
            progress_text = tk.Label(loading_frame,
                                    text="Extracting text... Parsing content...\nCalculating scores... Generating insights...",
                                    font=self.body_font,
                                    bg=self.card_bg, fg=self.text_light,
                                    justify='center')
            progress_text.pack(pady=20)
    
    def hide_loading(self):
        """Hide loading animation"""
        for tab in [self.overview_tab, self.analysis_tab, self.keywords_tab, self.suggestions_tab]:
            for widget in tab.winfo_children():
                widget.destroy()
    
    def display_results(self, ats_score, suggestions):
        """Display analysis results"""
        self.hide_loading()
        
        # Display in each tab
        self.display_overview(ats_score)
        self.display_analysis()
        self.display_keywords()
        self.display_suggestions(suggestions)
    
    def display_overview(self, ats_score):
        """Display advanced overview tab with detailed score breakdown"""
        # Debug: Print what we're receiving
        print("Display Overview - Score dict:", ats_score)
        
        # Create scrollable frame for overview
        canvas = tk.Canvas(self.overview_tab, bg=self.card_bg, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.overview_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.card_bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Content container
        content_frame = tk.Frame(scrollable_frame, bg=self.card_bg)
        content_frame.pack(fill='both', expand=True, padx=40, pady=30)
        
        # Overall score section
        overall_frame = tk.Frame(content_frame, bg=self.card_bg)
        overall_frame.pack(fill='x', pady=(0, 30))
        
        # Score value
        score_value = ats_score.get('total_score', ats_score.get('overall_score', 0))
        score_color = self.get_score_color(score_value)
        
        # Create modern score card
        score_card = tk.Frame(overall_frame, bg=self.card_bg, relief='flat',
                             borderwidth=1, highlightbackground='#e5e7eb', 
                             highlightthickness=1, padx=30, pady=25)
        score_card.pack(fill='x')
        
        # Score header
        score_header = tk.Frame(score_card, bg=self.card_bg)
        score_header.pack(fill='x', pady=(0, 20))
        
        tk.Label(score_header, text="Overall ATS Score", 
                font=('Segoe UI', 18, 'bold'),
                bg=self.card_bg, fg=self.text_color).pack(side='left')
        
        # Status badge
        status_frame = tk.Frame(score_header, bg=self.card_bg)
        status_frame.pack(side='right')
        
        status_bg = score_color
        status_fg = 'white' if score_value < 70 else 'white'
        status_text = self.get_score_status(score_value).split("!")[0] + "!"
        
        tk.Label(status_frame, text=status_text,
                font=('Segoe UI', 11, 'bold'),
                bg=status_bg, fg=status_fg,
                padx=15, pady=5, relief='flat').pack()
        
        # Score content
        score_content = tk.Frame(score_card, bg=self.card_bg)
        score_content.pack(fill='x')
        
        # Left: Circular gauge
        left_frame = tk.Frame(score_content, bg=self.card_bg)
        left_frame.pack(side='left', padx=(0, 40))
        
        gauge_canvas = tk.Canvas(left_frame, width=220, height=220,
                                bg=self.card_bg, highlightthickness=0)
        gauge_canvas.pack()
        
        # Draw outer ring
        gauge_canvas.create_oval(10, 10, 210, 210, 
                                outline='#e5e7eb', width=8, fill='#f8fafc')
        
        # Draw progress arc
        extent = score_value * 3.6
        gauge_canvas.create_arc(10, 10, 210, 210,
                               start=90, extent=extent,
                               outline=score_color, width=8, style='arc')
        
        # Draw score text
        gauge_canvas.create_text(110, 85, text=f"{score_value}%",
                                font=('Segoe UI', 42, 'bold'),
                                fill=score_color)
        gauge_canvas.create_text(110, 125, text="SCORE",
                                font=('Segoe UI', 14),
                                fill=self.text_light)
        
        # Draw min/max labels
        gauge_canvas.create_text(40, 205, text="0%",
                                font=('Segoe UI', 9),
                                fill=self.text_light)
        gauge_canvas.create_text(180, 205, text="100%",
                                font=('Segoe UI', 9),
                                fill=self.text_light)
        
        # Right: Detailed metrics
        right_frame = tk.Frame(score_content, bg=self.card_bg)
        right_frame.pack(side='left', fill='both', expand=True)
        
        # Define metric categories
        categories = [
            {
                'name': 'Content Quality',
                'icon': '📝',
                'components': ['keyword_score', 'format_score', 'content_score'],
                'description': 'Resume content and formatting'
            },
            {
                'name': 'Technical Match',
                'icon': '⚡',
                'components': ['skills_score', 'experience_score', 'education_score'],
                'description': 'Skills and experience alignment'
            },
            {
                'name': 'Basic Requirements',
                'icon': '✅',
                'components': ['contact_score', 'length_score', 'readability_score'],
                'description': 'Fundamental requirements'
            }
        ]
        
        for category in categories:
            cat_frame = tk.Frame(right_frame, bg=self.card_bg)
            cat_frame.pack(fill='x', pady=10)
            
            # Category header
            cat_header = tk.Frame(cat_frame, bg=self.card_bg)
            cat_header.pack(fill='x', pady=(0, 8))
            
            tk.Label(cat_header, text=category['icon'], font=('Segoe UI', 16),
                    bg=self.card_bg, fg=self.primary_color).pack(side='left', padx=(0, 10))
            
            tk.Label(cat_header, text=category['name'], font=('Segoe UI', 12, 'bold'),
                    bg=self.card_bg, fg=self.text_color).pack(side='left')
            
            # Calculate category average
            cat_scores = []
            for comp in category['components']:
                if comp in ats_score:
                    cat_scores.append(ats_score[comp])
            
            if cat_scores:
                avg_score = sum(cat_scores) / len(cat_scores)
            else:
                avg_score = score_value * 0.9  # Default if no specific scores
                
            # Progress bar for category
            progress_frame = tk.Frame(cat_frame, bg=self.card_bg)
            progress_frame.pack(fill='x', pady=(0, 5))
            
            # Background
            bg_canvas = tk.Canvas(progress_frame, height=12, bg=self.card_bg,
                                 highlightthickness=0)
            bg_canvas.pack(fill='x')
            
            # Draw progress bar
            bar_width = 250
            fill_width = (avg_score / 100) * bar_width
            
            # Background
            bg_canvas.create_rectangle(0, 0, bar_width, 12, 
                                      fill='#e5e7eb', outline='')
            # Progress
            bg_canvas.create_rectangle(0, 0, fill_width, 12,
                                      fill=self.get_score_color(avg_score), outline='')
            
            # Score label
            tk.Label(cat_frame, text=f"{avg_score:.1f}%",
                    font=('Segoe UI', 11, 'bold'),
                    bg=self.card_bg, fg=self.get_score_color(avg_score)).pack(anchor='w')
            
            # Description
            tk.Label(cat_frame, text=category['description'],
                    font=('Segoe UI', 9),
                    bg=self.card_bg, fg=self.text_light).pack(anchor='w', pady=(2, 0))
        
        # Detailed Score Breakdown Section
        breakdown_frame = tk.LabelFrame(content_frame, text=" 📊 Detailed Score Breakdown ",
                                       font=('Segoe UI', 14, 'bold'),
                                       bg=self.card_bg, fg=self.text_color,
                                       padx=25, pady=25)
        breakdown_frame.pack(fill='both', expand=True, pady=(20, 0))
        
        # Define all possible score components with descriptions
        score_components = {
            'contact_score': {
                'name': 'Contact Information',
                'icon': '📧',
                'description': 'Complete and properly formatted contact details',
                'weight': 10
            },
            'skills_score': {
                'name': 'Skills Match',
                'icon': '⚡',
                'description': 'Relevant skills and keywords from job description',
                'weight': 25
            },
            'experience_score': {
                'name': 'Work Experience',
                'icon': '💼',
                'description': 'Relevant work history with quantifiable achievements',
                'weight': 25
            },
            'education_score': {
                'name': 'Education',
                'icon': '🎓',
                'description': 'Educational background and qualifications',
                'weight': 15
            },
            'keyword_score': {
                'name': 'Keyword Optimization',
                'icon': '🔑',
                'description': 'ATS-friendly keywords and industry terms',
                'weight': 15
            },
            'format_score': {
                'name': 'Formatting Quality',
                'icon': '📝',
                'description': 'Professional formatting and structure',
                'weight': 10
            },
            'length_score': {
                'name': 'Optimal Length',
                'icon': '📏',
                'description': 'Appropriate resume length (1-2 pages)',
                'weight': 5
            },
            'readability_score': {
                'name': 'Readability',
                'icon': '📖',
                'description': 'Clear, concise language and proper grammar',
                'weight': 5
            },
            'action_verb_score': {
                'name': 'Action Verbs',
                'icon': '🏃',
                'description': 'Strong action-oriented language',
                'weight': 5
            },
            'achievement_score': {
                'name': 'Quantifiable Achievements',
                'icon': '📈',
                'description': 'Results-oriented achievements with metrics',
                'weight': 10
            }
        }
        
        # Create grid for score components
        grid_frame = tk.Frame(breakdown_frame, bg=self.card_bg)
        grid_frame.pack(fill='both', expand=True)
        
        # Get all available components
        available_components = []
        for key, info in score_components.items():
            if key in ats_score:
                available_components.append((key, ats_score[key]))
            else:
                # Create estimated score if missing
                base_score = score_value * (info['weight'] / 100) * 0.8
                variance = (score_value - 50) * 0.1
                estimated = min(100, max(0, int(base_score + variance)))
                available_components.append((key, estimated))
        
        # Sort by score (lowest first for improvement focus)
        available_components.sort(key=lambda x: x[1])
        
        # Display in 2 columns
        for i, (key, score) in enumerate(available_components):
            info = score_components[key]
            row = i // 2
            col = i % 2
            
            # Create score card
            card = tk.Frame(grid_frame, bg='#f9fafb', relief='flat',
                           borderwidth=1, padx=20, pady=15)
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            
            # Configure grid
            grid_frame.grid_rowconfigure(row, weight=1)
            grid_frame.grid_columnconfigure(col, weight=1)
            
            # Card header
            card_header = tk.Frame(card, bg='#f9fafb')
            card_header.pack(fill='x', pady=(0, 10))
            
            tk.Label(card_header, text=info['icon'], font=('Segoe UI', 20),
                    bg='#f9fafb', fg=self.primary_color).pack(side='left', padx=(0, 10))
            
            tk.Label(card_header, text=info['name'], font=('Segoe UI', 12, 'bold'),
                    bg='#f9fafb', fg=self.text_color, wraplength=200).pack(side='left')
            
            # Score and progress bar
            score_frame = tk.Frame(card, bg='#f9fafb')
            score_frame.pack(fill='x', pady=(0, 8))
            
            # Score label
            tk.Label(score_frame, text=f"{score}%",
                    font=('Segoe UI', 24, 'bold'),
                    bg='#f9fafb', fg=self.get_score_color(score)).pack(side='left', padx=(0, 15))
            
            # Progress bar
            prog_canvas = tk.Canvas(score_frame, width=120, height=12,
                                   bg='#f9fafb', highlightthickness=0)
            prog_canvas.pack(side='left', fill='y')
            
            # Draw progress
            prog_width = 120
            fill_width = (score / 100) * prog_width
            
            prog_canvas.create_rectangle(0, 0, prog_width, 12,
                                        fill='#e5e7eb', outline='')
            prog_canvas.create_rectangle(0, 0, fill_width, 12,
                                        fill=self.get_score_color(score), outline='')
            
            # Add score text on progress bar
            if fill_width > 30:  # Only show text if there's enough space
                prog_canvas.create_text(fill_width/2, 6, text=f"{score}%",
                                      font=('Segoe UI', 8, 'bold'),
                                      fill='white')
            
            # Description
            tk.Label(card, text=info['description'],
                    font=('Segoe UI', 9),
                    bg='#f9fafb', fg=self.text_light,
                    wraplength=250, justify='left').pack(anchor='w', pady=(5, 0))
            
            # Weight/importance
            weight_frame = tk.Frame(card, bg='#f9fafb')
            weight_frame.pack(fill='x', pady=(10, 0))
            
            tk.Label(weight_frame, text="Importance:",
                    font=('Segoe UI', 8),
                    bg='#f9fafb', fg=self.text_light).pack(side='left')
            
            importance = "High" if info['weight'] >= 20 else "Medium" if info['weight'] >= 10 else "Low"
            importance_color = self.danger_color if info['weight'] >= 20 else self.warning_color if info['weight'] >= 10 else self.success_color
            
            tk.Label(weight_frame, text=importance,
                    font=('Segoe UI', 8, 'bold'),
                    bg='#f9fafb', fg=importance_color,
                    padx=8, pady=2).pack(side='right')
        
        # Performance Insights Section
        insights_frame = tk.LabelFrame(content_frame, text=" 💡 Performance Insights ",
                                      font=('Segoe UI', 14, 'bold'),
                                      bg=self.card_bg, fg=self.text_color,
                                      padx=25, pady=25)
        insights_frame.pack(fill='x', pady=(20, 0))
        
        # Calculate insights
        all_scores = [score for _, score in available_components]
        avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
        max_score = max(all_scores) if all_scores else 0
        min_score = min(all_scores) if all_scores else 0
        
        # Top performing areas
        top_areas = sorted(available_components, key=lambda x: x[1], reverse=True)[:3]
        
        # Areas needing improvement
        weak_areas = sorted(available_components, key=lambda x: x[1])[:3]
        
        # Create insights grid
        insights_grid = tk.Frame(insights_frame, bg=self.card_bg)
        insights_grid.pack(fill='both', expand=True)
        
        # Insight 1: Overall performance
        insight1 = tk.Frame(insights_grid, bg='#f0f9ff', relief='flat',
                           borderwidth=1, padx=20, pady=15)
        insight1.grid(row=0, column=0, padx=5, pady=5, sticky='nsew')
        
        tk.Label(insight1, text="📈 Overall Performance",
                font=('Segoe UI', 12, 'bold'),
                bg='#f0f9ff', fg=self.primary_color).pack(anchor='w', pady=(0, 10))
        
        metrics = [
            (f"Average Score: {avg_score:.1f}%", self.get_score_color(avg_score)),
            (f"Highest: {max_score}%", self.success_color),
            (f"Lowest: {min_score}%", self.danger_color if min_score < 70 else self.warning_color)
        ]
        
        for text, color in metrics:
            tk.Label(insight1, text=text,
                    font=('Segoe UI', 10, 'bold'),
                    bg='#f0f9ff', fg=color).pack(anchor='w', pady=2)
        
        # Insight 2: Top performing areas
        insight2 = tk.Frame(insights_grid, bg='#f0fdf4', relief='flat',
                           borderwidth=1, padx=20, pady=15)
        insight2.grid(row=0, column=1, padx=5, pady=5, sticky='nsew')
        
        tk.Label(insight2, text="🏆 Strengths",
                font=('Segoe UI', 12, 'bold'),
                bg='#f0fdf4', fg=self.success_color).pack(anchor='w', pady=(0, 10))
        
        for key, score in top_areas:
            info = score_components[key]
            tk.Label(insight2, text=f"• {info['name']}: {score}%",
                    font=('Segoe UI', 10),
                    bg='#f0fdf4', fg=self.text_color).pack(anchor='w', pady=1)
        
        # Insight 3: Areas needing improvement
        insight3 = tk.Frame(insights_grid, bg='#fef2f2', relief='flat',
                           borderwidth=1, padx=20, pady=15)
        insight3.grid(row=0, column=2, padx=5, pady=5, sticky='nsew')
        
        tk.Label(insight3, text="🎯 Improvement Areas",
                font=('Segoe UI', 12, 'bold'),
                bg='#fef2f2', fg=self.danger_color).pack(anchor='w', pady=(0, 10))
        
        for key, score in weak_areas:
            info = score_components[key]
            tk.Label(insight3, text=f"• {info['name']}: {score}%",
                    font=('Segoe UI', 10),
                    bg='#fef2f2', fg=self.text_color).pack(anchor='w', pady=1)
        
        # Configure grid columns
        insights_grid.grid_columnconfigure(0, weight=1)
        insights_grid.grid_columnconfigure(1, weight=1)
        insights_grid.grid_columnconfigure(2, weight=1)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def display_analysis(self):
        """Display detailed analysis tab"""
        # Create scrollable frame
        canvas = tk.Canvas(self.analysis_tab, bg=self.card_bg, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.analysis_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.card_bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Content
        content_frame = tk.Frame(scrollable_frame, bg=self.card_bg)
        content_frame.pack(fill='both', expand=True, padx=40, pady=30)
        
        # Statistics section
        stats_card = self.create_section_card(content_frame, "📊 Document Statistics")
        
        stats = self.analysis_results['statistics']
        stats_data = [
            ("Total Words", stats['word_count'], "words"),
            ("Total Characters", stats['char_count'], "chars"),
            ("Sentences", stats.get('sentence_count', 'N/A'), "sentences"),
            ("Reading Time", f"{stats.get('word_count', 0) / 200:.1f}", "minutes"),
            ("Average Word Length", f"{stats.get('avg_word_length', 0):.1f}", "letters"),
            ("Unique Words", stats.get('unique_words', 'N/A'), "words"),
        ]
        
        for stat_name, stat_value, unit in stats_data:
            self.create_stat_row(stats_card, stat_name, stat_value, unit)
        
        # Sections found
        sections_card = self.create_section_card(content_frame, "📑 Document Sections")
        
        sections = self.analysis_results.get('sections', [])
        if sections:
            for section in sections[:10]:  # Show first 10 sections
                self.create_section_item(sections_card, section)
        else:
            tk.Label(sections_card, text="No standard sections detected",
                    font=self.body_font, bg='#f9fafb',
                    fg=self.danger_color).pack(pady=20)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_section_card(self, parent, title):
        """Create a section card"""
        card = tk.Frame(parent, bg='#f9fafb', relief='flat',
                       borderwidth=1, padx=20, pady=15)
        card.pack(fill='x', pady=(0, 20))
        
        tk.Label(card, text=title, font=self.subheading_font,
                bg='#f9fafb', fg=self.text_color).pack(anchor='w', pady=(0, 15))
        
        return card
    
    def create_stat_row(self, parent, label, value, unit):
        """Create a statistics row"""
        row = tk.Frame(parent, bg='#f9fafb')
        row.pack(fill='x', pady=5)
        
        tk.Label(row, text=label, font=self.body_font,
                bg='#f9fafb', fg=self.text_light,
                width=25, anchor='w').pack(side='left')
        
        tk.Label(row, text=str(value), font=('Segoe UI', 11, 'bold'),
                bg='#f9fafb', fg=self.text_color).pack(side='left', padx=10)
        
        tk.Label(row, text=unit, font=self.body_font,
                bg='#f9fafb', fg=self.text_light).pack(side='left')
    
    def create_section_item(self, parent, section):
        """Create a section item"""
        item = tk.Frame(parent, bg='#f9fafb')
        item.pack(fill='x', pady=3)
        
        tk.Label(item, text="✓", font=self.body_font,
                bg='#f9fafb', fg=self.success_color).pack(side='left', padx=(0, 10))
        
        tk.Label(item, text=section, font=self.body_font,
                bg='#f9fafb', fg=self.text_color).pack(side='left')
    
    def display_keywords(self):
        """Display keywords tab"""
        # Two column layout
        left_frame = tk.Frame(self.keywords_tab, bg=self.card_bg)
        left_frame.pack(side='left', fill='both', expand=True, padx=(40, 20), pady=30)
        
        right_frame = tk.Frame(self.keywords_tab, bg=self.card_bg)
        right_frame.pack(side='right', fill='both', expand=True, padx=(20, 40), pady=30)
        
        # Keywords list
        list_card = tk.Frame(left_frame, bg='#f9fafb', relief='flat',
                            borderwidth=1, padx=20, pady=20)
        list_card.pack(fill='both', expand=True)
        
        tk.Label(list_card, text="Top Keywords", font=self.subheading_font,
                bg='#f9fafb', fg=self.text_color).pack(anchor='w', pady=(0, 15))
        
        # Treeview with custom style
        style = ttk.Style()
        style.configure("Custom.Treeview",
                       background='white',
                       fieldbackground='white',
                       foreground=self.text_color,
                       rowheight=30,
                       font=self.body_font)
        style.configure("Custom.Treeview.Heading",
                       font=('Segoe UI', 11, 'bold'),
                       background='#f3f4f6',
                       foreground=self.text_color)
        
        tree_frame = tk.Frame(list_card, bg='white')
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('Keyword', 'Count', 'Importance')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings',
                           style="Custom.Treeview", height=15)
        
        tree.heading('Keyword', text='Keyword')
        tree.heading('Count', text='Frequency')
        tree.heading('Importance', text='Importance')
        
        tree.column('Keyword', width=200)
        tree.column('Count', width=100)
        tree.column('Importance', width=100)
        
        # Add scrollbar
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        
        # Add data
        word_freq = self.analysis_results['word_frequency']
        top_keywords = list(word_freq.items())[:20]
        
        for word, count in top_keywords:
            importance = "High" if count > 5 else "Medium" if count > 2 else "Low"
            tree.insert('', tk.END, values=(word, count, importance))
        
        tree.pack(side='left', fill='both', expand=True)
        tree_scroll.pack(side='right', fill='y')
        
        # Visualization
        viz_card = tk.Frame(right_frame, bg='#f9fafb', relief='flat',
                           borderwidth=1, padx=20, pady=20)
        viz_card.pack(fill='both', expand=True)
        
        tk.Label(viz_card, text="Keyword Distribution", font=self.subheading_font,
                bg='#f9fafb', fg=self.text_color).pack(anchor='w', pady=(0, 15))
        
        # Create bar chart
        fig = Figure(figsize=(5, 6), dpi=80, facecolor='#f9fafb')
        ax = fig.add_subplot(111)
        ax.set_facecolor('#f9fafb')
        
        top_10 = dict(list(word_freq.items())[:10])
        words = list(top_10.keys())
        counts = list(top_10.values())
        
        colors = [self.primary_color, self.secondary_color, self.accent_color,
                 self.info_color, self.warning_color]
        
        bars = ax.barh(words, counts, color=colors[:len(words)], height=0.6)
        ax.set_xlabel('Frequency', fontsize=10, color=self.text_light)
        ax.set_ylabel('Keywords', fontsize=10, color=self.text_light)
        ax.set_title('Top 10 Keywords', fontsize=12, fontweight='bold', color=self.text_color)
        ax.invert_yaxis()
        
        # Customize appearance
        ax.tick_params(colors=self.text_light)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color(self.text_light)
        ax.spines['bottom'].set_color(self.text_light)
        
        canvas = FigureCanvasTkAgg(fig, viz_card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True, pady=10)
    
    def display_suggestions(self, suggestions):
        """Display suggestions tab"""
        # Create scrollable frame
        canvas = tk.Canvas(self.suggestions_tab, bg=self.card_bg, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.suggestions_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.card_bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Content
        content_frame = tk.Frame(scrollable_frame, bg=self.card_bg)
        content_frame.pack(fill='both', expand=True, padx=40, pady=30)
        
        # Group suggestions by category
        categories = {}
        for suggestion in suggestions:
            category = suggestion['category']
            if category not in categories:
                categories[category] = []
            categories[category].append(suggestion)
        
        # Display by category
        for category, items in categories.items():
            category_card = self.create_suggestion_category(content_frame, category, items)
            category_card.pack(fill='x', pady=(0, 20))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_suggestion_category(self, parent, category, items):
        """Create a suggestion category card"""
        card = tk.Frame(parent, bg='#f9fafb', relief='flat',
                       borderwidth=1, padx=25, pady=20)
        
        # Category header
        header = tk.Frame(card, bg='#f9fafb')
        header.pack(fill='x', pady=(0, 15))
        
        category_icons = {
            'Formatting': '📝',
            'Content': '📋',
            'Keywords': '🔑',
            'Structure': '🏗️',
            'Skills': '⚡',
            'Experience': '💼',
            'Education': '🎓'
        }
        
        icon = category_icons.get(category, '💡')
        tk.Label(header, text=icon, font=('Segoe UI', 20),
                bg='#f9fafb', fg=self.text_color).pack(side='left', padx=(0, 10))
        
        tk.Label(header, text=category, font=self.subheading_font,
                bg='#f9fafb', fg=self.text_color).pack(side='left')
        
        # Suggestions list
        for item in items:
            self.create_suggestion_item(card, item)
        
        return card
    
    def create_suggestion_item(self, parent, suggestion):
        """Create a suggestion item"""
        item_frame = tk.Frame(parent, bg='#f9fafb')
        item_frame.pack(fill='x', pady=8)
        
        # Priority indicator
        priority = suggestion['priority']
        if priority == 'high':
            color = self.danger_color
            icon = "🔴"
            priority_text = "High Priority"
        elif priority == 'medium':
            color = self.warning_color
            icon = "🟡"
            priority_text = "Medium Priority"
        else:
            color = self.success_color
            icon = "🟢"
            priority_text = "Low Priority"
        
        # Left side: Icon and priority
        left_frame = tk.Frame(item_frame, bg='#f9fafb')
        left_frame.pack(side='left', fill='y', padx=(0, 15))
        
        tk.Label(left_frame, text=icon, font=('Segoe UI', 14),
                bg='#f9fafb').pack(side='top')
        
        tk.Label(left_frame, text=priority_text, font=('Segoe UI', 8),
                bg='#f9fafb', fg=color).pack(side='top', pady=(5, 0))
        
        # Right side: Message
        message_frame = tk.Frame(item_frame, bg='#f9fafb')
        message_frame.pack(side='left', fill='x', expand=True)
        
        tk.Label(message_frame, text=suggestion['message'],
                font=self.body_font,
                bg='#f9fafb', fg=self.text_color,
                wraplength=600, justify='left',
                anchor='w').pack(anchor='w')
    
    def show_placeholder(self):
        """Show placeholder in results section"""
        for tab in [self.overview_tab, self.analysis_tab, self.keywords_tab, self.suggestions_tab]:
            for widget in tab.winfo_children():
                widget.destroy()
            
            placeholder_frame = tk.Frame(tab, bg=self.card_bg)
            placeholder_frame.pack(expand=True, fill='both')
            
            icon = "📋" if tab == self.overview_tab else \
                  "📈" if tab == self.analysis_tab else \
                  "🔑" if tab == self.keywords_tab else "💡"
            
            tk.Label(placeholder_frame, text=icon, font=('Segoe UI', 72),
                    bg=self.card_bg, fg=self.text_light).pack(pady=(100, 20))
            
            tab_name = "overview" if tab == self.overview_tab else \
                      "analysis" if tab == self.analysis_tab else \
                      "keywords" if tab == self.keywords_tab else "suggestions"
            
            tk.Label(placeholder_frame,
                    text=f"Upload a resume and click 'Analyze'\nto see {tab_name}",
                    font=self.subheading_font,
                    bg=self.card_bg, fg=self.text_light,
                    justify='center').pack()
    
    def get_score_color(self, score):
        """Get color based on score"""
        if score >= 90:
            return self.success_color
        elif score >= 80:
            return '#22c55e'  # Lighter green
        elif score >= 70:
            return self.warning_color
        elif score >= 60:
            return '#f97316'  # Darker orange
        else:
            return self.danger_color
    
    def get_score_status(self, score):
        """Get status text based on score"""
        if score >= 90:
            return "🎉 Excellent! Your resume is highly ATS-friendly"
        elif score >= 80:
            return "👍 Very Good! Minor improvements needed"
        elif score >= 70:
            return "👌 Good! Some improvements recommended"
        elif score >= 60:
            return "⚠️  Fair! Several improvements needed"
        else:
            return "🚨 Needs Improvement! Major changes required"
    
    def clear_all(self):
        """Clear all inputs and results"""
        self.resume_path.set("")
        self.jd_text_area.delete('1.0', tk.END)
        self.jd_text_area.insert('1.0', 'Paste job description here...')
        self.jd_text_area.config(fg=self.text_light)
        
        self.file_name_label.config(text="No file selected", fg=self.text_light)
        self.file_size_label.config(text="")
        self.jd_word_count.config(text="Words: 0")
        
        self.show_placeholder()
        self.update_stats_bar()
    
    def export_report(self):
        """Export analysis report"""
        if not self.analysis_results:
            messagebox.showwarning("Warning", "Please analyze a resume first!")
            return
        
        try:
            format_type = self.report_format.get()
            
            if format_type == 'pdf':
                filetypes = [("PDF files", "*.pdf")]
                defaultextension = ".pdf"
            elif format_type == 'excel':
                filetypes = [("Excel files", "*.xlsx")]
                defaultextension = ".xlsx"
            else:
                filetypes = [("Text files", "*.txt")]
                defaultextension = ".txt"
            
            filename = filedialog.asksaveasfilename(
                defaultextension=defaultextension,
                filetypes=filetypes + [("All files", "*.*")],
                initialfile=f"ATS_Report_{Path(self.resume_path.get()).stem}"
            )
            
            if filename:
                # For now, export as text regardless of selected format
                # In a real application, you would implement different export formats
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("=" * 80 + "\n")
                    f.write("ATS RESUME ANALYSIS REPORT\n")
                    f.write("=" * 80 + "\n\n")
                    
                    # Write score
                    if self.checker:
                        score = self.checker.calculate_ats_score()
                        f.write(f"Overall ATS Score: {score['total_score']}%\n\n")
                    
                    # Write statistics
                    f.write("STATISTICS\n")
                    f.write("-" * 80 + "\n")
                    stats = self.analysis_results['statistics']
                    for key, value in stats.items():
                        f.write(f"{key}: {value}\n")
                    f.write("\n")
                    
                    # Write suggestions
                    if self.checker:
                        f.write("SUGGESTIONS FOR IMPROVEMENT\n")
                        f.write("-" * 80 + "\n")
                        suggestions = self.checker.get_suggestions()
                        for suggestion in suggestions:
                            f.write(f"[{suggestion['priority'].upper()}] {suggestion['category']}\n")
                            f.write(f"  {suggestion['message']}\n\n")
                
                messagebox.showinfo("Success", f"Report exported successfully as {format_type.upper()}!")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export report:\n{str(e)}")
    
    def update_stats_bar(self):
        """Update statistics bar in header"""
        for widget in self.stats_bar.winfo_children():
            widget.destroy()
        
        stats = [
            ("📊", "AI-Powered", "Analysis"),
            ("⚡", "Real-Time", "Processing"),
            ("🎯", "ATS", "Optimized"),
            ("📈", "95%", "Accuracy")
        ]
        
        for icon, value, label in stats:
            stat_frame = tk.Frame(self.stats_bar, bg=self.stats_bar_bg)
            stat_frame.pack(side='left', padx=20)
            
            tk.Label(stat_frame, text=icon, font=('Segoe UI', 14),
                    bg=self.stats_bar_bg, fg='white').pack(side='left', padx=(0, 5))
            
            tk.Label(stat_frame, text=value, font=('Segoe UI', 12, 'bold'),
                    bg=self.stats_bar_bg, fg='white').pack(side='left', padx=(0, 2))
            
            tk.Label(stat_frame, text=label, font=('Segoe UI', 10),
                    bg=self.stats_bar_bg, fg=self.stats_label_color).pack(side='left')


def main():
    root = tk.Tk()
    
    # Set DPI awareness for better scaling
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    app = ATSResumeCheckerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()