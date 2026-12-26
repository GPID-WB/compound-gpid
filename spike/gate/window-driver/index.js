// Only the development window opened for this trial may handle its requests.
const fs = require('fs');
const path = require('path');
const v = require('vscode');

exports.activate = async context => {
    const file = name => path.join(__dirname, name);
    const project = fs.readFileSync(file('project'), 'utf8');
    const matches = () => v.workspace.workspaceFolders?.length === 1 &&
        v.workspace.workspaceFolders[0].uri.fsPath === project;
    if (context.extensionMode !== v.ExtensionMode.Development || !matches()) return;
    const write = (name, value) => {
        fs.writeFileSync(file(name + '.tmp'), JSON.stringify(value));
        fs.renameSync(file(name + '.tmp'), file(name));
    };
    const run = v.commands.executeCommand;
    const version = id => v.extensions.getExtension(id)?.packageJSON.version ?? null;
    let busy = false;
    let expires = Infinity;
    let loading = false;
    let offered = [];
    const posit = /positron/i.test(v.env.appName);
    async function loadModels() {
        loading = true;
        try {
            offered = (await v.lm.selectChatModels({vendor: 'copilot'})).map(m => m.id);
        } catch { offered = []; }
        finally { loading = false; }
    }
    const timer = setInterval(async () => {
        if (!matches()) return;
        if (fs.existsSync(file('close')) || Date.now() >= expires) {
            clearInterval(timer);
            await run('workbench.action.closeWindow');
            return;
        }
        if (posit && !loading && !offered.length) void loadModels();
        write('live', {offered, app_version: v.version, trusted: v.workspace.isTrusted,
            posit: version('posit.assistant'), copilot: version('github.copilot-chat'),
            kilo: version('kilocode.kilo-code')});
        fs.rmSync(file('opening'), {force: true});
        if (busy || !fs.existsSync(file('command'))) return;
        busy = true;
        const cmd = JSON.parse(fs.readFileSync(file('command'), 'utf8'));
        fs.unlinkSync(file('command'));
        try {
            expires = Date.now() + 1000 * cmd.idle;
            if (!v.workspace.isTrusted) {
                write('response', {reason: 'Workspace trust required', unsent: true});
                return;
            }
            if (cmd.host === 'posit') {
                if (!cmd.id && cmd.model?.startsWith('copilot/')) {
                    const id = cmd.model.split('/')[1];
                    const config = v.workspace.getConfiguration('assistant');
                    if (config.get('defaultModel.id') !== id ||
                            config.get('defaultModel.thinkingEffort') !== cmd.effort) {
                        write('response', {reason: 'Open a fresh project for a different model or effort', unsent: true});
                        return;
                    }
                }
                await run('posit-assistant.newChat', {prompt: cmd.prompt, behavior: 'submit',
                    target: cmd.id ? 'auto' : 'new', conversationId: cmd.id || undefined});
            } else if (cmd.host === 'copilot') {
                if (!cmd.id) await run('workbench.action.chat.newChat');
                const selector = cmd.model ? {vendor: cmd.model.split('/')[0],
                    id: cmd.model.split('/')[1]} : undefined;
                await run('workbench.action.chat.open', {mode: 'agent', query: cmd.prompt,
                    modelSelector: selector});
            } else {
                await run('kilo-code.new.focusChatInput');
                write('response', {reason: 'Kilo exposes focus but no prompt submission command'});
                return;
            }
            write('response', {});
        } catch (error) {
            write('response', {reason: 'Editor rejected the chat command'});
        } finally { busy = false; }
    }, 400);
    context.subscriptions.push({dispose: () => {
        clearInterval(timer);
        for (const name of ['opening', 'live']) fs.rmSync(file(name), {force: true});
    }});
};
