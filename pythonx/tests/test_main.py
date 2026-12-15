#!/usr/bin/env python
# coding: utf-8
"""Offline regression tests; no Vim process or browser is started."""

import os
import shutil
import sys
import tempfile
import types
import unittest

sys.dont_write_bytecode = True
PYTHONX = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, PYTHONX)
sys.modules['vim'] = types.ModuleType('vim')
import markdown_preview


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.directory = os.path.realpath(tempfile.mkdtemp(prefix='markdown-preview-test-'))
        self.cwd = os.getcwd()
        self.open_browser = markdown_preview.webbrowser.open
        self.system = markdown_preview.platform.system
        self.addCleanup(shutil.rmtree, self.directory)
        self.addCleanup(os.chdir, self.cwd)
        self.addCleanup(setattr, markdown_preview.webbrowser, 'open', self.open_browser)
        self.addCleanup(setattr, markdown_preview.platform, 'system', self.system)
        os.chdir(self.directory)
        self.urls = []
        self.values = {
            'a:args1': 'GitHub',
            'a:args2': 'Solarized_Dark',
            "exists('g:PluginDir')": '1',
            'g:PluginDir': os.path.join(self.directory, 'plugin'),
            '$HOME': self.directory,
            "has('nvim')": '0',
        }
        markdown_preview.vim.eval = self.values.__getitem__
        markdown_preview.vim.current = types.ModuleType('current')
        markdown_preview.vim.current.buffer = ['# Sample', '', '**bold**']
        markdown_preview.webbrowser.open = self.urls.append
        markdown_preview.platform.system = lambda: 'Linux'

    def test_uses_bundled_renderer(self):
        self.assertIn(os.path.realpath(markdown_preview.mistune.__file__),
                      (os.path.join(PYTHONX, 'mistune.py'),
                       os.path.join(PYTHONX, 'mistune.pyc')))

    def test_buffer_renders_markdown(self):
        html = markdown_preview.getBuff()
        self.assertIn('<h1>Sample</h1>', html)
        self.assertIn('<strong>bold</strong>', html)

    def test_empty_buffer(self):
        markdown_preview.vim.current.buffer = []
        self.assertEqual(markdown_preview.getBuff(), '')

    def test_raw_html_in_buffer_is_preserved(self):
        markdown_preview.vim.current.buffer = ['<div>sample</div>']
        self.assertIn('<div>sample</div>', markdown_preview.getBuff())

    def test_default_markdown_escapes_html(self):
        html = markdown_preview.markdown('<div>sample</div>')
        self.assertNotIn('<div>', html)
        self.assertIn('&lt;div&gt;', html)

    def test_custom_resource_directory_and_styles(self):
        html = markdown_preview.getHead('GitHub', 'Solarized_Dark')
        resources = os.path.join(self.values['g:PluginDir'], 'resources')
        self.assertIn(resources + '/github.css', html)
        self.assertIn(resources + '/code-styles/solarized_dark.css', html)
        self.assertIn(resources + '/js/mermaid.js', html)

    def test_empty_styles_use_defaults(self):
        html = markdown_preview.getHead('', '')
        self.assertIn('/github.css', html)
        self.assertIn('/code-styles/default.css', html)

    def test_default_vim_resource_directory(self):
        self.values["exists('g:PluginDir')"] = '0'
        self.assertIn(os.path.join(self.directory, '.vim', 'bundle',
                                  'markdown-preview.vim', 'resources'),
                      markdown_preview.getHead())

    def test_default_neovim_resource_directory(self):
        self.values["exists('g:PluginDir')"] = '0'
        self.values["has('nvim')"] = '1'
        self.assertIn(os.path.join(self.directory, '.nvim', 'bundle',
                                  'markdown-preview.vim', 'resources'),
                      markdown_preview.getHead())

    def test_default_preview_writes_file_and_requests_browser(self):
        markdown_preview.markdownPreviewWithDefaultCodeStyle()
        with open('tmp.html') as reader:
            html = reader.read()
        self.assertIn('<h1>Sample</h1>', html)
        self.assertIn('/code-styles/default.css', html)
        self.assertIn('</body></html>', html)
        self.assertEqual(self.urls, ['file:///' + self.directory + '/tmp.html'])

    def test_custom_preview_writes_selected_style(self):
        markdown_preview.markdownPreviewWithCustomCodeStyle()
        with open('tmp.html') as reader:
            html = reader.read()
        self.assertIn('/code-styles/solarized_dark.css', html)
        self.assertEqual(len(self.urls), 1)


if __name__ == '__main__':
    unittest.main()
