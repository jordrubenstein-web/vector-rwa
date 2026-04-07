//! Vector RWA — bond token escrow for collateralized loans.
//!
//! **deposit_bond_token**: borrower SPL-transfers bond tokens into the escrow vault ATA.
//! **repay_and_release**: after repayment, PDA authority releases bond to borrower.
//! **liquidate_on_default**: on default, PDA authority transfers bond to lender (automatic path).

use anchor_lang::prelude::*;
use anchor_spl::token::{self, Mint, Token, TokenAccount, Transfer};

declare_id!("VecBondEscrow1111111111111111111111111111111");

#[program]
pub mod vector_bond_escrow {
    use super::*;

    pub fn create_escrow(ctx: Context<CreateEscrow>, loan_id: u64) -> Result<()> {
        let escrow = &mut ctx.accounts.escrow;
        escrow.loan_id = loan_id;
        escrow.borrower = ctx.accounts.borrower.key();
        escrow.lender_beneficiary = ctx.accounts.lender_beneficiary.key();
        escrow.bond_mint = ctx.accounts.bond_mint.key();
        escrow.state = LoanState::AwaitingCollateral as u8;
        escrow.bump = ctx.bumps.escrow;
        Ok(())
    }

    /// Borrower-owned ATA → escrow vault ATA (borrower signs).
    pub fn deposit_bond_token(ctx: Context<DepositBond>, amount: u64) -> Result<()> {
        require!(amount > 0, EscrowError::ZeroAmount);
        let escrow = &mut ctx.accounts.escrow;
        require!(
            escrow.state == LoanState::AwaitingCollateral as u8
                || escrow.state == LoanState::Active as u8,
            EscrowError::InvalidState
        );

        let cpi = CpiContext::new(
            ctx.accounts.token_program.to_account_info(),
            Transfer {
                from: ctx.accounts.borrower_bond_ata.to_account_info(),
                to: ctx.accounts.escrow_bond_vault.to_account_info(),
                authority: ctx.accounts.borrower.to_account_info(),
            },
        );
        token::transfer(cpi, amount)?;
        escrow.state = LoanState::Active as u8;
        Ok(())
    }

    /// Full repayment: vault → borrower (integrate debt oracle in production).
    pub fn repay_and_release(ctx: Context<RepayRelease>) -> Result<()> {
        let escrow = &mut ctx.accounts.escrow;
        require!(escrow.state == LoanState::Active as u8, EscrowError::InvalidState);

        let seeds: &[&[u8]] = &[
            b"escrow",
            &escrow.loan_id.to_le_bytes(),
            &[escrow.bump],
        ];
        let signer: &[&[&[u8]]] = &[seeds];

        let amt = ctx.accounts.escrow_bond_vault.amount;
        let cpi = CpiContext::new_with_signer(
            ctx.accounts.token_program.to_account_info(),
            Transfer {
                from: ctx.accounts.escrow_bond_vault.to_account_info(),
                to: ctx.accounts.borrower_bond_ata.to_account_info(),
                authority: ctx.accounts.escrow_authority.to_account_info(),
            },
            signer,
        );
        token::transfer(cpi, amt)?;
        escrow.state = LoanState::Repaid as u8;
        Ok(())
    }

    /// Default: vault → lender beneficiary (PDA signs). Wire oracle / missed-payment check off-chain or via remaining accounts.
    pub fn liquidate_on_default(ctx: Context<Liquidate>) -> Result<()> {
        let escrow = &mut ctx.accounts.escrow;
        require!(escrow.state == LoanState::Active as u8, EscrowError::InvalidState);
        escrow.state = LoanState::Defaulted as u8;

        let seeds: &[&[u8]] = &[
            b"escrow",
            &escrow.loan_id.to_le_bytes(),
            &[escrow.bump],
        ];
        let signer: &[&[&[u8]]] = &[seeds];

        let amt = ctx.accounts.escrow_bond_vault.amount;
        let cpi = CpiContext::new_with_signer(
            ctx.accounts.token_program.to_account_info(),
            Transfer {
                from: ctx.accounts.escrow_bond_vault.to_account_info(),
                to: ctx.accounts.lender_bond_ata.to_account_info(),
                authority: ctx.accounts.escrow_authority.to_account_info(),
            },
            signer,
        );
        token::transfer(cpi, amt)?;
        Ok(())
    }
}

#[account]
pub struct EscrowAccount {
    pub loan_id: u64,
    pub borrower: Pubkey,
    pub lender_beneficiary: Pubkey,
    pub bond_mint: Pubkey,
    pub state: u8,
    pub bump: u8,
}

impl EscrowAccount {
    pub const INIT_SPACE: usize = 8 + 32 + 32 + 32 + 1 + 1;
}

#[derive(Clone, Copy, PartialEq, Eq)]
#[repr(u8)]
pub enum LoanState {
    AwaitingCollateral = 0,
    Active = 1,
    Repaid = 2,
    Defaulted = 3,
}

#[derive(Accounts)]
#[instruction(loan_id: u64)]
pub struct CreateEscrow<'info> {
    #[account(mut)]
    pub payer: Signer<'info>,
    #[account(
        init,
        payer = payer,
        space = 8 + EscrowAccount::INIT_SPACE,
        seeds = [b"escrow", loan_id.to_le_bytes().as_ref()],
        bump
    )]
    pub escrow: Account<'info, EscrowAccount>,
    /// CHECK: borrower
    pub borrower: UncheckedAccount<'info>,
    /// CHECK: lender receives bond on default
    pub lender_beneficiary: UncheckedAccount<'info>,
    pub bond_mint: Account<'info, Mint>,
    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct DepositBond<'info> {
    #[account(mut)]
    pub borrower: Signer<'info>,
    #[account(
        mut,
        seeds = [b"escrow", escrow.loan_id.to_le_bytes().as_ref()],
        bump = escrow.bump,
    )]
    pub escrow: Account<'info, EscrowAccount>,
    #[account(mut)]
    pub borrower_bond_ata: Account<'info, TokenAccount>,
    #[account(mut)]
    pub escrow_bond_vault: Account<'info, TokenAccount>,
    pub token_program: Program<'info, Token>,
}

#[derive(Accounts)]
pub struct RepayRelease<'info> {
    pub authority: Signer<'info>,
    #[account(
        mut,
        seeds = [b"escrow", escrow.loan_id.to_le_bytes().as_ref()],
        bump = escrow.bump,
    )]
    pub escrow: Account<'info, EscrowAccount>,
    #[account(mut)]
    pub borrower_bond_ata: Account<'info, TokenAccount>,
    #[account(mut)]
    pub escrow_bond_vault: Account<'info, TokenAccount>,
    /// CHECK: PDA that owns `escrow_bond_vault`
    #[account(
        seeds = [b"escrow", escrow.loan_id.to_le_bytes().as_ref()],
        bump = escrow.bump,
    )]
    pub escrow_authority: AccountInfo<'info>,
    pub token_program: Program<'info, Token>,
}

#[derive(Accounts)]
pub struct Liquidate<'info> {
    pub authority: Signer<'info>,
    #[account(
        mut,
        seeds = [b"escrow", escrow.loan_id.to_le_bytes().as_ref()],
        bump = escrow.bump,
    )]
    pub escrow: Account<'info, EscrowAccount>,
    #[account(mut)]
    pub escrow_bond_vault: Account<'info, TokenAccount>,
    #[account(mut)]
    pub lender_bond_ata: Account<'info, TokenAccount>,
    /// CHECK: PDA that owns `escrow_bond_vault`
    #[account(
        seeds = [b"escrow", escrow.loan_id.to_le_bytes().as_ref()],
        bump = escrow.bump,
    )]
    pub escrow_authority: AccountInfo<'info>,
    pub token_program: Program<'info, Token>,
}

#[error_code]
pub enum EscrowError {
    #[msg("Amount must be positive")]
    ZeroAmount,
    #[msg("Invalid loan state for this instruction")]
    InvalidState,
}
