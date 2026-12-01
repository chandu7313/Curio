# ─── GitHub Actions → EC2 deploy access ─────────────────────────────────────
#
# The CD workflow (.github/workflows/cd.yml) signs in to AWS with GitHub's
# OIDC token (no long-lived AWS keys in GitHub). The role it assumes can do
# exactly one thing: add/remove an SSH rule on the Curio security group, so
# the runner can open port 22 for its own IP while it deploys and close it
# afterwards. SSH stays closed to everyone else.

variable "github_repository" {
  description = "GitHub repository (owner/name) allowed to deploy"
  type        = string
  default     = "chandu7313/Curio"
}

# GitHub now puts immutable IDs in the OIDC subject, e.g.
#   repo:chandu7313@152697164/Curio@1442642038:ref:refs/heads/main
# Pinning the IDs means a deleted-and-recreated repo with the same name can't
# deploy. Find them in CloudTrail (AssumeRoleWithWebIdentity -> userName).
variable "github_repository_with_ids" {
  description = "owner@ownerId/repo@repoId as it appears in GitHub's OIDC subject claim"
  type        = string
  default     = "chandu7313@152697164/Curio@1442642038"
}

variable "github_deploy_branch" {
  description = "Only workflows running on this branch may assume the deploy role"
  type        = string
  default     = "main"
}

resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

data "aws_iam_policy_document" "github_deploy_trust" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values = [
        "repo:${var.github_repository_with_ids}:ref:refs/heads/${var.github_deploy_branch}",
        "repo:${var.github_repository}:ref:refs/heads/${var.github_deploy_branch}",
      ]
    }
  }
}

resource "aws_iam_role" "github_deploy" {
  name                 = "${var.project_name}-github-deploy"
  description          = "Assumed by GitHub Actions to open SSH for the duration of a deploy"
  assume_role_policy   = data.aws_iam_policy_document.github_deploy_trust.json
  max_session_duration = 3600
}

data "aws_iam_policy_document" "github_deploy_permissions" {
  statement {
    sid = "ToggleSshRuleOnCurioSecurityGroup"
    actions = [
      "ec2:AuthorizeSecurityGroupIngress",
      "ec2:RevokeSecurityGroupIngress",
    ]
    resources = [aws_security_group.curio_sg.arn]
  }
}

resource "aws_iam_role_policy" "github_deploy" {
  name   = "toggle-ssh-ingress"
  role   = aws_iam_role.github_deploy.id
  policy = data.aws_iam_policy_document.github_deploy_permissions.json
}
