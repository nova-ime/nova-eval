// rime_replay：把 nova-eval.tsv 里的输入码逐键送进 librime，记下每句最后的整句结果。
//
// 用法：
//   rime_replay [选项] <用户目录> <data/nova-eval.tsv> > out.tsv
// 选项：
//   --schema ID        方案 ID（默认 nova）
//   --shared DIR       共享数据目录（默认和用户目录相同）
//   --log DIR          librime 日志目录（默认不写日志文件）
//   --keys zrm|pinyin  用哪一列做输入码（默认 zrm）
//   --sep none|auto    pinyin 时音节之间怎么分隔：none 直接连写（默认）；
//                      auto 在以 a/o/e 开头的音节前加 '（例如 xi'an）
//   --context-prop P   每句开始前用 set_property(P, 上文) 把 context 列交给方案；
//                      Nova 用 nova_lm_history。不给这个选项就不传上文
//   --final menu|commit
//                      menu：取最后一键后候选菜单的第一项（默认，和 Nova 公布的数字同一测法）
//                      commit：最后一键后调用 commit_composition，取上屏文字
//   --option NAME=0|1  每个会话开始时 set_option（可重复，最多 16 个）；
//                      例如 Nova 用全拼时加 --option quanpin=1
//   --wait N           建好第一个会话后等 N 秒（让方案加载模型）
//   --limit N          只跑前 N 句（试跑用）
// 输出：每句一行「id<TAB>结果」，可直接交给 nova_eval.score。
// 每句用一个新会话，句与句之间不共享状态；不会写入用户词库以外的文件。
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "rime_api.h"

#define MAXF 16

static void usage(void) {
  fprintf(stderr,
          "usage: rime_replay [--schema ID] [--shared DIR] [--log DIR] [--keys zrm|pinyin]\n"
          "                   [--sep none|auto] [--context-prop NAME] [--final menu|commit]\n"
          "                   [--option NAME=0|1] [--wait N] [--limit N] <user_dir> <nova-eval.tsv>\n");
  exit(2);
}

// 按 TAB 切一行，返回字段数（就地修改 line）。
static int split(char *line, char **f) {
  int n = 0;
  f[n++] = line;
  for (char *c = line; *c && n < MAXF; c++)
    if (*c == '\t') { *c = 0; f[n++] = c + 1; }
  return n;
}

static int col(char **hdr, int n, const char *name) {
  for (int i = 0; i < n; i++) if (!strcmp(hdr[i], name)) return i;
  fprintf(stderr, "数据文件缺少列：%s\n", name);
  exit(1);
}

// 把全拼列（空格分隔）转成按键串。
static void pinyin_keys(const char *py, int auto_sep, char *out, size_t cap) {
  size_t n = 0;
  for (const char *c = py; *c && n + 2 < cap; c++) {
    if (*c == ' ') continue;
    if (auto_sep && n > 0 && c[-1] == ' ' && strchr("aoe", *c)) out[n++] = '\'';
    out[n++] = *c;
  }
  out[n] = 0;
}

int main(int argc, char **argv) {
  const char *schema = "nova", *shared = NULL, *logdir = NULL, *keys_col = "zrm", *ctx_prop = NULL;
  int auto_sep = 0, use_commit = 0, wait = 0;
  long limit = -1;
  char *opt_name[16];
  int opt_val[16], nopt = 0;
  int i = 1;
  for (; i < argc && !strncmp(argv[i], "--", 2); i += 2) {
    if (i + 1 >= argc) usage();
    const char *k = argv[i], *v = argv[i + 1];
    if (!strcmp(k, "--schema")) schema = v;
    else if (!strcmp(k, "--shared")) shared = v;
    else if (!strcmp(k, "--log")) logdir = v;
    else if (!strcmp(k, "--keys")) keys_col = v;
    else if (!strcmp(k, "--sep")) auto_sep = !strcmp(v, "auto");
    else if (!strcmp(k, "--context-prop")) ctx_prop = v;
    else if (!strcmp(k, "--final")) use_commit = !strcmp(v, "commit");
    else if (!strcmp(k, "--wait")) wait = atoi(v);
    else if (!strcmp(k, "--limit")) limit = atol(v);
    else if (!strcmp(k, "--option") && nopt < 16) {
      char *eq = strchr(argv[i + 1], '=');
      if (!eq) usage();
      *eq = 0;
      opt_name[nopt] = argv[i + 1];
      opt_val[nopt++] = atoi(eq + 1) != 0;
    } else usage();
  }
  if (argc - i != 2) usage();
  if (strcmp(keys_col, "zrm") && strcmp(keys_col, "pinyin")) usage();
  const char *user_dir = argv[i], *data = argv[i + 1];

  FILE *f = fopen(data, "r");
  if (!f) { perror(data); return 1; }
  static char hline[4096], line[1 << 16], keys[4096];
  char *hdr[MAXF], *fld[MAXF];
  if (!fgets(hline, sizeof hline, f)) { fprintf(stderr, "数据文件是空的\n"); return 1; }
  hline[strcspn(hline, "\r\n")] = 0;
  int nh = split(hline, hdr);
  int c_id = col(hdr, nh, "id"), c_keys = col(hdr, nh, keys_col), c_ctx = col(hdr, nh, "context");

  RimeApi *api = rime_get_api();
  RIME_STRUCT(RimeTraits, traits);
  traits.shared_data_dir = shared ? shared : user_dir;
  traits.user_data_dir = user_dir;
  traits.app_name = "rime.nova-eval-replay";
  traits.log_dir = logdir ? logdir : "";  // 空字符串：日志只写到 stderr
  traits.min_log_level = 2;
  api->setup(&traits);
  api->initialize(&traits);
  if (api->start_maintenance(False)) api->join_maintenance_thread();

  long row = 0;
  int waited = 0;
  while (fgets(line, sizeof line, f) && (limit < 0 || row < limit)) {
    line[strcspn(line, "\r\n")] = 0;
    if (!*line) continue;
    int n = split(line, fld);
    if (n < nh) { fprintf(stderr, "第 %ld 行字段不够，跳过\n", row + 2); continue; }
    row++;
    if (!strcmp(keys_col, "pinyin")) pinyin_keys(fld[c_keys], auto_sep, keys, sizeof keys);
    else snprintf(keys, sizeof keys, "%s", fld[c_keys]);

    RimeSessionId s = api->create_session();
    if (!s || !api->select_schema(s, schema)) {
      fprintf(stderr, "无法建立会话或选不到方案 %s（先确认用户目录里已部署这个方案）\n", schema);
      return 1;
    }
    for (int k = 0; k < nopt; k++) api->set_option(s, opt_name[k], opt_val[k] ? True : False);
    if (!waited++ && wait > 0) sleep(wait);
    if (ctx_prop) api->set_property(s, ctx_prop, *fld[c_ctx] ? fld[c_ctx] : "-");
    for (const char *c = keys; *c; c++) api->process_key(s, (unsigned char)*c, 0);

    const char *result = "";
    static char buf[8192];
    buf[0] = 0;
    if (use_commit) {
      if (api->commit_composition(s)) {
        RIME_STRUCT(RimeCommit, cm);
        if (api->get_commit(s, &cm)) {
          snprintf(buf, sizeof buf, "%s", cm.text ? cm.text : "");
          api->free_commit(&cm);
        }
      }
      result = buf;
    } else {
      RIME_STRUCT(RimeContext, ctx);
      if (api->get_context(s, &ctx)) {
        if (ctx.menu.num_candidates > 0 && ctx.menu.candidates[0].text)
          snprintf(buf, sizeof buf, "%s", ctx.menu.candidates[0].text);
        api->free_context(&ctx);
      }
      result = buf;
    }
    for (char *c = (char *)result; *c; c++) if (*c == '\t' || *c == '\n') *c = ' ';
    printf("%s\t%s\n", fld[c_id], result);
    fflush(stdout);
    api->destroy_session(s);
  }
  fclose(f);
  api->finalize();
  fprintf(stderr, "完成 %ld 句\n", row);
  return 0;
}
