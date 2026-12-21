import webbrowser
import api
import gui
import ui
import wx
import addonHandler

addonHandler.initTranslation()

DONATION_URL = "https://sociabuzz.com/corneliusmoda/tribe"


class DonationDialog(wx.Dialog):
	def __init__(self, parent, title, message):
		super(DonationDialog, self).__init__(parent, title=title, size=(580, 420))
		self.Centre()

		panel = wx.Panel(self)
		vbox = wx.BoxSizer(wx.VERTICAL)

		self.lbl_message = wx.StaticText(panel, label=_("&Message"))
		vbox.Add(self.lbl_message, 0, wx.LEFT | wx.RIGHT | wx.TOP, 15)

		self.txt_message = wx.TextCtrl(
			panel,
			value=message,
			style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2
		)
		vbox.Add(self.txt_message, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 15)

		btn_sizer = wx.WrapSizer(wx.HORIZONTAL)

		self.btn_donate = wx.Button(
			panel,
			label=_("&Donate Worldwide (PayPal / Card / Google Pay / Local)")
		)
		self.btn_donate.Bind(wx.EVT_BUTTON, self.on_open_donation)
		btn_sizer.Add(self.btn_donate, 0, wx.ALL, 5)

		self.btn_copy = wx.Button(panel, label=_("Copy Donation &Link"))
		self.btn_copy.Bind(wx.EVT_BUTTON, self.on_copy_link)
		btn_sizer.Add(self.btn_copy, 0, wx.ALL, 5)

		self.btn_close = wx.Button(panel, wx.ID_CANCEL, label=_("&Close"))
		self.btn_close.Bind(wx.EVT_BUTTON, self.on_close)
		btn_sizer.Add(self.btn_close, 0, wx.ALL, 5)

		vbox.Add(btn_sizer, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
		panel.SetSizer(vbox)

		self.Bind(wx.EVT_CHAR_HOOK, self.on_key_hook)
		self.txt_message.SetFocus()

	def on_open_donation(self, evt):
		try:
			webbrowser.open(DONATION_URL)
			ui.message(_("Donation page opened in your browser. Thank you for your support!"))
		except Exception:
			pass

	def on_copy_link(self, evt):
		try:
			api.copyToClip(DONATION_URL)
			ui.message(_("Donation link copied to clipboard. Thank you for supporting Voice Input!"))
		except Exception:
			pass

	def on_close(self, evt):
		self.EndModal(wx.ID_CANCEL)

	def on_key_hook(self, evt):
		if evt.GetKeyCode() == wx.WXK_ESCAPE:
			self.EndModal(wx.ID_CANCEL)
		else:
			evt.Skip()


def request_donations(parent_window=None):
	parent = parent_window or gui.mainFrame
	title = _("Support the Future of Voice Input")
	# Translators: Keep the donation link placeholder and paragraph breaks.
	message = _(
		"Thank you for using Voice Input for NVDA!\n\n"
		"Voice Input is a free, open-source accessibility add-on built to make speech-to-text dictation "
		"and real-time translation fast and effortless for screen reader users worldwide.\n\n"
		"In version 1.0.4, Voice Input now supports multiple AI speech providers (Groq, Google Gemini, "
		"OpenAI, Deepgram, and any Custom OpenAI-compatible API), auto language detection, and new quick shortcuts.\n\n"
		"If Voice Input helps your daily work or studies, please consider supporting its continued development "
		"with a small donation via SociaBuzz (supports PayPal, Visa/Mastercard, Google Pay, Apple Pay, and Indonesian e-wallets).\n\n"
		"Donation link: {donation_url}\n\n"
		"Every contribution—no matter how small—is deeply appreciated!"
	).format(donation_url=DONATION_URL)

	def _show():
		gui.mainFrame.prePopup()
		try:
			dlg = DonationDialog(parent, title, message)
			try:
				dlg.ShowModal()
			finally:
				dlg.Destroy()
		finally:
			gui.mainFrame.postPopup()

	wx.CallAfter(_show)
