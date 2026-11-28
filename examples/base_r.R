args <- commandArgs(trailingOnly=TRUE)
if (length(args) != 1) stop("expected project root")
root <- file.path(args[1], "data")
read <- function(x) read.csv(file.path(root, x), colClasses="character", check.names=FALSE)
frame <- read("population/frame_c1.csv")
design <- read("anchor/design_colleges.csv")
pairs <- read("anchor/design_joint_pi.csv")
invited <- read("anchor/participants.csv")
counts <- table(frame$college_id[frame$part_time == "1"])
chosen <- design[design$selected_c1 == "1", ]
y <- as.numeric(counts[chosen$college_id])
pi <- as.numeric(chosen$pi_college)
if (anyNA(y) || length(pi) != 16) stop("design/college join")
estimated <- sum(y/pi)
variance <- 0
for (i in seq_len(nrow(chosen)-1)) {
  for (j in (i+1):nrow(chosen)) {
    if (chosen$region[i] != chosen$region[j]) next
    pair <- pairs[pairs$region == chosen$region[i] &
                  ((pairs$college_a == chosen$college_id[i] & pairs$college_b == chosen$college_id[j]) |
                   (pairs$college_a == chosen$college_id[j] & pairs$college_b == chosen$college_id[i])), ]
    if (nrow(pair) != 1) stop("joint pi join")
    pij <- as.numeric(pair$pi_joint)
    variance <- variance + (pi[i]*pi[j]/pij-1)*(y[i]/pi[i]-y[j]/pi[j])^2
  }
}
n <- nrow(frame)
truth <- sum(frame$part_time == "1")
respondents <- invited$responded_baseline == "1"
values <- c(population_n=n, population_part_time=truth, invited_n=nrow(invited),
            invited_part_time=sum(invited$part_time == "1"), respondents_n=sum(respondents),
            respondents_part_time=sum(invited$part_time == "1" & respondents),
            selected_colleges=nrow(chosen), certainty_colleges=sum(chosen$certainty == "1"),
            population_share=truth/n, invited_share=mean(invited$part_time == "1"),
            respondent_share=mean(invited$part_time[respondents] == "1"),
            ht_part_time_total=estimated, ht_share=estimated/n,
            syg_variance_total=variance, design_se_share=sqrt(variance)/n,
            observed_gap_share=(estimated-truth)/n)
cat("{",paste(sprintf('"%s":%.17g',names(values),values),collapse=","),"}",sep="")
